import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from asgiref.sync import async_to_sync, sync_to_async
from .models import Notification
from utils.ws.date_time_helper import serialize_datetime

User = get_user_model()

class NotificationConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for real-time notifications"""
    
    async def connect(self):
        """Connect to the notification group for the user"""
        if self.scope["user"].is_anonymous:
            await self.close()
            return
            
        self.user_id = self.scope["user"].id
        self.notification_group_name = f"notifications_{self.user_id}"
        
        # Join notification group
        await self.channel_layer.group_add(
            self.notification_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Send unread notifications count on connect
        count = await self.get_unread_count()
        await self.send(text_data=json.dumps({
            'type': 'unread_count',
            'count': count
        }))
    
    async def disconnect(self, close_code):
        """Disconnect from the notification group"""
        if hasattr(self, 'notification_group_name'):
            await self.channel_layer.group_discard(
                self.notification_group_name,
                self.channel_name
            )
    
    async def receive(self, text_data):
        """Handle messages from WebSocket"""
        data = json.loads(text_data)
        action = data.get('action')
        
        if action == 'mark_as_read':
            notification_id = data.get('id')
            if notification_id:
                await self.mark_notification_read(notification_id)
                await self.send_unread_count()
            
        elif action == 'mark_all_as_read':
            await self.mark_all_read()
            await self.send_unread_count()
            
        elif action == 'get_notifications':
            page = data.get('page', 1)
            notifications = await self.get_notifications(page)
            await self.send(text_data=json.dumps({
                'type': 'notifications_list',
                'notifications': notifications
            }))
    
    async def notification_message(self, event):
        """Handle notification message from channel layer"""
        message = event['message']
        
        # Send message to WebSocket
        await self.send(text_data=json.dumps(message))
        
        # Also send updated unread count
        await self.send_unread_count()
    
    @database_sync_to_async
    def get_unread_count(self):
        """Get count of unread notifications for the user"""
        return Notification.objects.filter(
            recipient_id=self.user_id,
            is_read=False
        ).count()
    
    @database_sync_to_async
    def mark_notification_read(self, notification_id):
        """Mark a single notification as read"""
        try:
            notification = Notification.objects.get(
                id=notification_id, 
                recipient_id=self.user_id
            )
            notification.mark_as_read()
            return True
        except Notification.DoesNotExist:
            return False
    
    @database_sync_to_async
    def mark_all_read(self):
        """Mark all notifications as read for the user"""
        Notification.objects.filter(
            recipient_id=self.user_id, 
            is_read=False
        ).update(is_read=True)
    
    @database_sync_to_async
    def get_notifications(self, page=1):
        """Get paginated notifications for the user"""
        from django.core.paginator import Paginator
        from .serializers import NotificationSerializer
        
        page_size = 10
        notifications = Notification.objects.filter(recipient_id=self.user_id)
        paginator = Paginator(notifications, page_size)
        page_obj = paginator.get_page(page)
        
        serializer = NotificationSerializer(page_obj, many=True)
        return {
            'results': serialize_datetime(serializer.data),
            'count': paginator.count,
            'total_pages': paginator.num_pages,
            'current_page': page,
            'has_next': page_obj.has_next(),
            'has_previous': page_obj.has_previous()
        }
    
    async def send_unread_count(self):
        """Send updated unread count to the user"""
        count = await self.get_unread_count()
        await self.send(text_data=json.dumps({
            'type': 'unread_count',
            'count': count
        }))
