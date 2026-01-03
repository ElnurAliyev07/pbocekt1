from channels.generic.websocket import AsyncWebsocketConsumer
import json
from asgiref.sync import sync_to_async
from apps.workspace.models import Task
from django.contrib.auth import get_user_model
from ..models import TaskMessage
from datetime import datetime
from django.utils import timezone

from api.user.serializers import UserListSerializer

User = get_user_model()

def serialize_datetime(dt):
    """Convert datetime to ISO format string"""
    if isinstance(dt, datetime):
        if timezone.is_aware(dt):
            return dt.isoformat()
        return timezone.make_aware(dt).isoformat()
    return dt

def serialize_user_data(user_data):
    """Ensure all datetime fields in user data are serialized"""
    if not isinstance(user_data, dict):
        return user_data
    
    serialized = {}
    for key, value in user_data.items():
        if isinstance(value, datetime):
            serialized[key] = serialize_datetime(value)
        elif isinstance(value, dict):
            serialized[key] = serialize_user_data(value)
        elif isinstance(value, list):
            serialized[key] = [serialize_user_data(item) for item in value]
        else:
            serialized[key] = value
    return serialized

class TaskChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['task_id']
        self.room_group_name = f'chat_{self.room_name}'
        self.user = self.scope.get('user', None)

        # Gruba bağlan
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        # Gruptan ayrıl
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message = text_data_json['message']

        # Mesajı kaydet ve created_at değerini al
        message_data = await self.save_message(message)

        # Send message to room group
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message,
                'user': message_data['user'],
                'created_at': message_data['created_at'],
            }
        )
        
        # Notify task participants' chat lists
        participants = await self.get_task_participants()
        for participant_id in participants:
            await self.channel_layer.group_send(
                f'chat_list_{participant_id}',
                {'type': 'chat_list_update'}
            )

    async def chat_message(self, event):
        # Mesajı WebSocket'e gönder
        await self.send(text_data=json.dumps({
            'message': event['message'],
            'user': event['user'],
            'created_at': event['created_at'],
        }))

    @sync_to_async
    def get_user_data(self):
        if self.user.is_authenticated:
            user_data = UserListSerializer(self.user).data
            return serialize_user_data(user_data)
        return {'user': 'Anonymous'}

    @sync_to_async
    def save_message(self, message):
        task = Task.objects.get(id=self.room_name)
        task_message = TaskMessage.objects.create(task=task, user=self.user, message=message)
        
        # Get user data and ensure it's serializable
        user_data = UserListSerializer(self.user).data
        user_data = serialize_user_data(user_data)
        
        return {
            'user': user_data,
            'created_at': serialize_datetime(task_message.created_at)
        }

    @sync_to_async
    def get_task_participants(self):
        task = Task.objects.get(id=self.room_name)
        # Get unique participants from task messages
        message_participants = set(TaskMessage.objects.filter(
            task=task
        ).values_list('user_id', flat=True))
        
        # Add task creator and assigned members
        message_participants.add(task.task_creator_id)
        message_participants.update(task.assigned_members.values_list('id', flat=True))
            
        return list(message_participants)
