from rest_framework import serializers
from .models import Notification, NotificationType, NotificationSetting
from api.user.serializers import UserListSerializer
from django.contrib.contenttypes.models import ContentType


class NotificationTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationType
        fields = ['id', 'code', 'description']


class ContentTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContentType
        fields = ['id', 'app_label', 'model']


class NotificationSerializer(serializers.ModelSerializer):
    notification_type_display = serializers.SerializerMethodField()
    notification_type = serializers.CharField(source='notification_type.code')
    notification_status_display = serializers.SerializerMethodField()
    sender = UserListSerializer(read_only=True)
    time_since = serializers.SerializerMethodField()
    content_type_info = serializers.SerializerMethodField()
    
    class Meta:
        model = Notification
        fields = [
            'id', 'recipient', 'notification_type', 'notification_type_display', 
            'notification_status', 'notification_status_display',
            'sender', 'workspace', 'content_type', 'object_id', 'content_type_info',
            'title', 'message', 'is_read', 'url', 'created_at', 'updated_at', 
            'time_since'
        ]
        read_only_fields = ['id', 'recipient', 'sender', 'created_at', 'updated_at']
    
    def get_notification_type_display(self, obj):
        return obj.notification_type.get_code_display() if obj.notification_type else None
    
    def get_notification_status_display(self, obj):
        return obj.get_notification_status_display()
    
    def get_time_since(self, obj):
        from django.utils import timezone
        from django.utils.timesince import timesince
        return timesince(obj.created_at, timezone.now())
    
    def get_content_type_info(self, obj):
        if obj.content_type and obj.object_id:
            try:
                return {
                    'app': obj.content_type.app_label,
                    'model': obj.content_type.model,
                    'id': obj.object_id
                }
            except:
                return None
        return None


class NotificationSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationSetting
        fields = [
            'id', 'user', 'email_notifications', 'push_notifications',
            'web_notifications', 'workspace_notifications', 'project_notifications',
            'task_notifications', 'comment_notifications', 'mention_notifications',
            'document_notifications', 'vacancy_notifications', 'payment_notifications'
        ]
        read_only_fields = ['id', 'user']
