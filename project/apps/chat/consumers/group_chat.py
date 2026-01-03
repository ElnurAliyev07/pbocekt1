from channels.generic.websocket import AsyncWebsocketConsumer
import json
from asgiref.sync import sync_to_async
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from ..models import GroupMessage, GroupChatRoom
from api.user.serializers import UserListSerializer
from django.utils import timezone

User = get_user_model()

class GroupChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f'chat_room_{self.room_id}'
        self.user = self.scope.get('user', None)

        # Kullanıcı kimlik doğrulaması ve yetki kontrolü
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

        # Kullanıcının katıldığı bilgisini gönder
        await self.notify_user_joined()

    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name'):
            # Kullanıcının ayrıldığı bilgisini gönder
            await self.notify_user_left()
            
            # Gruptan ayrıl
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            message_type = data.get('type')

            # Mesaj okuma isteği kontrolü
            if message_type == 'read_messages':
                await self.handle_read_messages(data.get('message_ids', []))
                return

            # Mevcut mesaj gönderme kodları...
            message = data.get('message', '').strip()
            message_type = data.get('type', 'message')
            reply_to_id = data.get('reply_to')  # Yanıt verilen mesaj ID'si
            file_url = data.get('file_url')  # Dosya/resim URL'i

            # Mesaj içeriği kontrolü
            if not message and not file_url:  # Dosya veya mesaj olmalı
                return
            
            # Mesaj tipi kontrolü
            allowed_types = ['message', 'image', 'file']
            if message_type not in allowed_types:
                return

            # Kullanıcının mesaj gönderme yetkisi kontrolü
            has_permission = await self.check_message_permission()
            if not has_permission:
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
            
            # Notify all members' chat lists
            members = await self.get_room_members()
            for member_id in members:
                await self.channel_layer.group_send(
                    f'chat_list_{member_id}',
                    {'type': 'chat_list_update'}
                )

            # Son mesaj zamanını güncelle
            await self.update_last_message_time()

        except json.JSONDecodeError:
            return
        except Exception as e:
            return

    async def chat_message(self, event):
        # WebSocket'e mesaj gönder
        await self.send(text_data=json.dumps({
            'message': event['message'],
            'message_type': event['message_type'],
            'user': event['user'],
            'created_at': event['created_at'],
        }))

    async def notify_user_joined(self):
        user_data = await self.get_user_data()
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'user_join',
                'user': user_data,
            }
        )

    async def notify_user_left(self):
        user_data = await self.get_user_data()
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'user_leave',
                'user': user_data,
            }
        )

    async def user_join(self, event):
        await self.send(text_data=json.dumps({
            'type': 'user_joined',
            'user': event['user'],
        }))

    async def user_leave(self, event):
        await self.send(text_data=json.dumps({
            'type': 'user_left',
            'user': event['user'],
        }))

    @sync_to_async
    def get_user_data(self):
        return UserListSerializer(self.user).data

    @sync_to_async
    def check_room_permission(self):
        try:
            chat_room = GroupChatRoom.objects.get(id=self.room_id)
            # Oda aktif mi kontrolü
            if not chat_room.is_active:
                return False
            
            # Kullanıcı odaya erişebilir mi kontrolü
            if not chat_room.can_access(self.user):
                return False

            self.chat_room = chat_room
            return True
        except GroupChatRoom.DoesNotExist:
            return False
            
    @sync_to_async
    def get_room_members(self):
        return list(self.chat_room.participants.values_list('id', flat=True))

    @sync_to_async
    def check_message_permission(self):
        # Kullanıcı mesaj gönderebilir mi kontrolü
        if not self.chat_room.can_send_message(self.user):
            return False
        
        # Kullanıcı engellenmiş mi kontrolü
        if self.chat_room.is_user_banned(self.user):
            return False
            
        return True

    @sync_to_async
    def save_message(self, message, message_type, reply_to_id=None, file_url=None):
        # Mesaj içeriği güvenlik kontrolü
        if len(message) > 5000:  # Maksimum mesaj uzunluğu
            raise ValueError("Message too long")
        
        reply_to = None
        if reply_to_id:
            try:
                reply_to = GroupMessage.objects.get(id=reply_to_id)
            except GroupMessage.DoesNotExist:
                pass

        message = GroupMessage.objects.create(
            room=self.chat_room,
            user=self.user,
            message=message,
            message_type=message_type,
            reply_to=reply_to,
            file_url=file_url
        )
        return message.created_at.isoformat()

    @sync_to_async
    def update_last_message_time(self):
        self.chat_room.last_message_at = timezone.now()
        self.chat_room.save()

    async def handle_read_messages(self, message_ids):
        """Mesajları okundu olarak işaretle ve diğer kullanıcılara bildir"""
        if not message_ids:
            return

        # Mesajları okundu olarak işaretle
        updated_messages = await self.mark_messages_as_read(message_ids)
        
        if updated_messages:
            # Diğer kullanıcılara bildir
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'messages_read',
                    'message_ids': message_ids,
                    'user': await self.get_user_data(),
                }
            )

    async def messages_read(self, event):
        """Mesaj okundu bilgisini WebSocket'e gönder"""
        await self.send(text_data=json.dumps({
            'type': 'messages_read',
            'message_ids': event['message_ids'],
            'user': event['user']
        }))

    @sync_to_async
    def mark_messages_as_read(self, message_ids):
        """Mesajları veritabanında okundu olarak işaretle"""
        try:
            # Sadece bu odadaki ve kullanıcının kendi göndermediği mesajları işaretle
            messages = GroupMessage.objects.filter(
                id__in=message_ids,
                room=self.chat_room
            ).exclude(
                user=self.user
            ).exclude(
                read_by=self.user
            )

            for message in messages:
                message.read_by.add(self.user)
                # Tüm katılımcılar mesajı okuduysa is_read'i True yap
                if message.read_by.count() == message.room.participants.count() - 1:
                    message.is_read = True
                    message.save()

            return True
        except Exception as e:
            print(f"Error marking messages as read: {e}")
            return False

    @sync_to_async
    def get_unread_messages(self):
        """Okunmamış mesajları getir"""
        try:
            messages = GroupMessage.objects.filter(
                room=self.chat_room
            ).exclude(
                read_by=self.user
            ).exclude(
                user=self.user
            ).values('id')
            
            return [msg['id'] for msg in messages]
        except Exception as e:
            print(f"Error getting unread messages: {e}")
            return []
