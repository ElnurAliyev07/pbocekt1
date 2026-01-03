from channels.generic.websocket import AsyncWebsocketConsumer
import json
from asgiref.sync import sync_to_async
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from ..models import PrivateMessage, PrivateChatRoom
from api.user.serializers import UserListSerializer
from django.utils import timezone
from channels.db import database_sync_to_async
from django_redis import get_redis_connection

User = get_user_model()

class PrivateChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # İki kullanıcı arasındaki chat room ID'sini oluştur
        users = sorted([
            self.scope['user'].id, 
            int(self.scope['url_route']['kwargs']['user_id'])
        ])
        self.room_id = f'private_{users[0]}_{users[1]}'
        self.room_group_name = f'chat_room_{self.room_id}'
        self.user = self.scope.get('user', None)

        # Kullanıcı kimlik doğrulaması
        if not self.user or not self.user.is_authenticated:
            await self.close()
            return

        # Sohbet odasının varlığını ve erişim yetkisini kontrol et
        try:
            has_permission = await self.check_room_permission()
            if not has_permission:
                await self.close()
                return
        except Exception as e:
            await self.close()
            return

        # Sohbet odasına katıl
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Okunmamış mesajları gönder
        unread_messages = await self.get_unread_messages()
        if unread_messages:
            await self.send(text_data=json.dumps({
                'type': 'unread_messages',
                'message_ids': unread_messages
            }))



    @sync_to_async
    def get_unread_messages(self):
        try:
            unread_messages = PrivateMessage.objects.filter(
                room=self.chat_room,
                is_read=False
            ).exclude(
                user=self.user
            ).values_list('id', flat=True)
            return list(unread_messages)
        except Exception as e:
            print(f"Error getting unread messages: {e}")
            return []

    @sync_to_async
    def check_room_permission(self):
        try:
            user2_id = int(self.scope['url_route']['kwargs']['user_id'])
            users = sorted([self.user.id, user2_id])
            
            chat_room = PrivateChatRoom.objects.filter(
                user1_id=users[0],
                user2_id=users[1]
            ).first()

            if not chat_room:
                # Oda yoksa oluştur
                user2 = User.objects.get(id=user2_id)
                chat_room = PrivateChatRoom.objects.create(
                    user1_id=users[0],
                    user2_id=users[1]
                )

            # Oda aktif mi ve kullanıcı erişebilir mi kontrolü
            if not chat_room.is_active or not chat_room.can_access(self.user):
                return False

            self.chat_room = chat_room
            return True
        except User.DoesNotExist:
            return False
        except Exception as e:
            print(f"Error in check_room_permission: {e}")
            return False

    @sync_to_async
    def save_message(self, message, message_type, reply_to_id=None, file_url=None):
        if len(message) > 5000:
            raise ValueError("Message too long")
        
        reply_to = None
        if reply_to_id:
            try:
                reply_to = PrivateMessage.objects.get(id=reply_to_id)
            except PrivateMessage.DoesNotExist:
                pass

        message = PrivateMessage.objects.create(
            room=self.chat_room,
            user=self.user,
            message=message,
            message_type=message_type,
            reply_to=reply_to,
            file_url=file_url
        )
        
        # Update room's last_message_at
        self.chat_room.last_message_at = message.created_at
        self.chat_room.save()
        
        return message.created_at.isoformat()

    @sync_to_async
    def mark_messages_as_read(self, message_ids):
        try:
            messages = PrivateMessage.objects.filter(
                id__in=message_ids,
                room=self.chat_room
            ).exclude(
                user=self.user
            ).exclude(
                is_read=True
            )

            for message in messages:
                message.mark_as_read(self.user)
            
            if messages:
                # Get the other user's ID to notify their chat list
                other_user_id = self.chat_room.user2.id if self.chat_room.user1 == self.user else self.chat_room.user1.id
                # Return the other user's ID if messages were marked as read
                return other_user_id
            return None
        except Exception as e:
            print(f"Error marking messages as read: {e}")
            return None

    @database_sync_to_async
    def set_user_online(self, user_id):
        redis_conn = get_redis_connection("default")
        redis_conn.sadd("online_users", user_id)

    @database_sync_to_async
    def set_user_offline(self, user_id):
        redis_conn = get_redis_connection("default")
        redis_conn.srem("online_users", user_id)

    def is_user_online(self, user_id):
        redis_conn = get_redis_connection("default")
        return bool(redis_conn.sismember("online_users", user_id))

    # Diğer metodlar group chat ile aynı...

    async def notify_user_joined(self):
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'user_join',
                'user_id': self.user.id,
            }
        )

    async def notify_user_left(self):
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'user_leave',
                'user_id': self.user.id,
            }
        )

    async def user_join(self, event):
        await self.send(text_data=json.dumps({
            'type': 'user_joined',
            'user_id': event['user_id'],
        }))

    async def user_leave(self, event):
        await self.send(text_data=json.dumps({
            'type': 'user_left',
            'user_id': event['user_id'],
        }))

    async def notify_user_status(self, event):
        user_id = event['user_id']
        is_online = self.is_user_online(user_id)
        if is_online:
            print("Kullanıcı çevrimiçi")
        else:
            print("Kullanıcı çevrimdışı")

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            message_type = data.get('type')
            
            if message_type == 'read_messages':
                message_ids = data.get('message_ids', [])
                if message_ids:
                    other_user_id = await self.mark_messages_as_read(message_ids)
                    if other_user_id:
                        # Notify both users' chat lists about read status update
                        await self.channel_layer.group_send(
                            f'chat_list_{self.user.id}',
                            {'type': 'chat_list_update'}
                        )
                        await self.channel_layer.group_send(
                            f'chat_list_{other_user_id}',
                            {'type': 'chat_list_update'}
                        )
                return
            
            message = data.get('message', '').strip()
            message_type = message_type or 'message'
            reply_to_id = data.get('reply_to')  # Yanıt verilen mesaj ID'si
            file_url = data.get('file_url')  # Dosya/resim URL'i

            # Mesaj içeriği kontrolü
            if not message and not file_url:  # Dosya veya mesaj olmalı
                return
            
            # Mesaj tipi kontrolü
            allowed_types = ['message', 'image', 'file']
            if message_type not in allowed_types:
                return

            # Mesajı kaydet ve timestamp al
            created_at = await self.save_message(
                message, 
                message_type,
                reply_to_id,
                file_url
            )
            
            # Kullanıcı bilgilerini al
            user_data = await self.get_user_data()

            # Send message to room group
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'message': message,
                    'message_type': message_type,
                    'user': user_data,
                    'created_at': created_at,
                    'reply_to': reply_to_id,
                    'file_url': file_url
                }
            )
            
            # Notify both users' chat lists
            other_user_id = int(self.scope['url_route']['kwargs']['user_id'])
            await self.channel_layer.group_send(
                f'chat_list_{self.user.id}',
                {'type': 'chat_list_update'}
            )
            await self.channel_layer.group_send(
                f'chat_list_{other_user_id}',
                {'type': 'chat_list_update'}
            )

        except json.JSONDecodeError:
            return
        except Exception as e:
            print(f"Error receiving message: {e}")
            return

    async def chat_message(self, event):
        # WebSocket'e mesaj gönder
        await self.send(text_data=json.dumps({
            'message': event['message'],
            'message_type': event['message_type'],
            'user': event['user'],
            'created_at': event['created_at'],
            'reply_to': event.get('reply_to'),
            'file_url': event.get('file_url')
        }))

    @sync_to_async
    def get_user_data(self):
        return UserListSerializer(self.user).data
