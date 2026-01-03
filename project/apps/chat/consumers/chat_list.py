from channels.generic.websocket import AsyncWebsocketConsumer
import json
from asgiref.sync import sync_to_async
from django.contrib.auth import get_user_model
from django.db.models import Q
from channels.db import database_sync_to_async
from django_redis import get_redis_connection
from ..models import PrivateChatRoom, PrivateMessage, GroupChatRoom, GroupMessage

User = get_user_model()

class ChatListConsumer(AsyncWebsocketConsumer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.room_group_name = None
        self.chat_type = None

    @database_sync_to_async
    def set_user_online(self):
        redis_conn = get_redis_connection("default")
        # Kullanıcı zaten çevrimiçi mi kontrol et
        was_online = redis_conn.sismember("online_users", self.user.id)
        redis_conn.sadd("online_users", self.user.id)
        
        # Eğer kullanıcı yeni çevrimiçi olduysa, ilgili kullanıcıların chat listelerini güncelle
        if not was_online:
            self.notify_contacts_status_change()

    @database_sync_to_async
    def remove_user_online(self):
        redis_conn = get_redis_connection("default")
        # Kullanıcı çevrimiçi mi kontrol et
        was_online = redis_conn.sismember("online_users", self.user.id)
        redis_conn.srem("online_users", self.user.id)
        
        # Eğer kullanıcı çevrimiçiydi ve şimdi çevrimdışı olduysa, ilgili kullanıcıların chat listelerini güncelle
        if was_online:
            self.notify_contacts_status_change()

    def notify_contacts_status_change(self):
        """Kullanıcının durumu değiştiğinde tüm bağlantılarına bildir"""
        # Özel sohbetlerdeki kişileri al
        private_contacts = set()
        private_rooms = PrivateChatRoom.objects.filter(
            Q(user1=self.user) | Q(user2=self.user)
        )
        for room in private_rooms:
            other_user = room.user2 if room.user1 == self.user else room.user1
            private_contacts.add(other_user.id)
        
        # Grup sohbetlerindeki kişileri al
        group_contacts = set()
        group_rooms = GroupChatRoom.objects.filter(participants=self.user)
        for room in group_rooms:
            for participant in room.participants.all():
                if participant.id != self.user.id:
                    group_contacts.add(participant.id)
        
        # Tüm bağlantıları birleştir
        all_contacts = private_contacts.union(group_contacts)
        
        # Her bir bağlantı için bir güncelleme görevi oluştur
        from asgiref.sync import async_to_sync
        for contact_id in all_contacts:
            async_to_sync(self.channel_layer.group_send)(
                f'chat_list_{contact_id}',
                {'type': 'chat_list_update'}
            )

    async def connect(self):
        self.user = self.scope.get('user', None)
        self.chat_type = self.scope['url_route']['kwargs'].get('chat_type')

        # Validate chat type if provided
        if self.chat_type and self.chat_type not in ['private', 'group']:
            await self.close()
            return

        # Kullanıcı kimlik doğrulaması
        if not self.user or not self.user.is_authenticated:
            await self.close()
            return

        # Create a personal channel group for this user
        self.room_group_name = f'chat_list_{self.user.id}'

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        # Set user as online and notify contacts
        await self.set_user_online()
        
        await self.accept()
        
        # Send initial chat list
        await self.send_chat_list()

    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name') and self.room_group_name is not None:
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )
        
        # Remove user from online users and notify contacts
        if hasattr(self, 'user') and self.user and self.user.is_authenticated:
            await self.remove_user_online()

    @database_sync_to_async
    def get_chat_list_data(self):
        chat_list = []
        
        # Get private chats if no type filter or type is private
        if not self.chat_type or self.chat_type == 'private':
            private_rooms = PrivateChatRoom.objects.filter(
                Q(user1=self.user) | Q(user2=self.user)
            ).select_related('user1', 'user2').order_by('-last_message_at')
            
            for room in private_rooms:
                other_user = room.user2 if room.user1 == self.user else room.user1
                last_message = room.messages.order_by('-created_at').first()
                unread_count = room.messages.filter(
                    is_read=False
                ).exclude(user=self.user).count()
                
                is_online = self.is_user_online(other_user.id)
                chat_list.append({
                    'id': f'private_{other_user.id}',
                    'type': 'private',
                    'title': f'{other_user.first_name} {other_user.last_name}'.strip() or other_user.username,
                    'participants': {
                        'id': other_user.id,
                        'username': other_user.username,
                        'full_name': f'{other_user.first_name} {other_user.last_name}'.strip(),
                        'is_online': is_online
                    },
                    'last_message': {
                        'content': last_message.message if last_message else None,
                        'timestamp': last_message.created_at.isoformat() if last_message else None,
                        'type': last_message.message_type if last_message else None,
                        'sender':  f'{last_message.user.first_name} {last_message.user.last_name}'.strip() if last_message else None
                    },
                    'unread_count': unread_count,
                    'avatar': other_user.user_profile.get_image()
                })
        
        # Get group chats if no type filter or type is group
        if not self.chat_type or self.chat_type == 'group':
            group_rooms = GroupChatRoom.objects.filter(
                participants=self.user,
                is_active=True
            ).order_by('-last_message_at')
            
            for room in group_rooms:
                last_message = room.messages.order_by('-created_at').first()
                unread_count = room.messages.filter(
                    is_read=False
                ).exclude(user=self.user).count()
                
                online_members = []
                for member in room.participants.all():
                    if member != self.user and self.is_user_online(member.id):
                        online_members.append(member.id)
                
                chat_list.append({
                    'id': f'group_{room.id}',
                    'type': 'group',
                    'title': room.name,
                    'participants': {
                        'total_count': room.participants.count(),
                        'online_count': len(online_members),
                        'online_members': online_members
                    },
                    'last_message': {
                        'content': last_message.message if last_message else None,
                        'timestamp': last_message.created_at.isoformat() if last_message else None,
                        'type': last_message.message_type if last_message else None,
                        'sender': f'{last_message.user.first_name} {last_message.user.last_name}'.strip() if last_message else None
                    },
                    'unread_count': unread_count,
                    'avatar': room.get_avatar() 
                })
        
        # Sort all chats by last message timestamp
        chat_list.sort(
            key=lambda x: x['last_message']['timestamp'] if x['last_message']['timestamp'] else '0',
            reverse=True
        )
        
        return chat_list

    def is_user_online(self, user_id):
        redis_conn = get_redis_connection("default")
        return bool(redis_conn.sismember("online_users", user_id))

    async def send_chat_list(self):
        chat_list = await self.get_chat_list_data()
        await self.send(text_data=json.dumps({
            'type': 'chat_list_update',
            'chat_list': chat_list
        }))

    async def chat_list_update(self, event):
        """
        Receive chat list update from room group
        """
        await self.send_chat_list()

    async def receive(self, text_data):
        """
        Receive message from WebSocket.
        Currently only used for manual refresh requests
        """
        try:
            data = json.loads(text_data)
            if data.get('type') == 'refresh':
                await self.send_chat_list()
        except json.JSONDecodeError:
            pass
