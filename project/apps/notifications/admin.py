from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import Notification, NotificationType, NotificationSetting


@admin.register(NotificationType)
class NotificationTypeAdmin(admin.ModelAdmin):
    list_display = ('code', 'description')
    search_fields = ('code',)
    ordering = ('code',)


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipient', 'notification_type', 'sender', 'title', 'is_read', 'created_at')
    list_filter = ('is_read', 'notification_type', 'created_at')
    search_fields = ('recipient__username', 'recipient__email', 'title', 'message')
    date_hierarchy = 'created_at'
    list_select_related = ('recipient', 'sender', 'notification_type', 'workspace')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('recipient', 'notification_type', 'sender', 'title', 'message', 'is_read')
        }),
        (_('Related Content'), {
            'fields': ('workspace', 'content_type', 'object_id', 'url')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at')
        }),
    )
    # raw_id_fields = ('recipient', 'sender', 'workspace')


@admin.register(NotificationSetting)
class NotificationSettingAdmin(admin.ModelAdmin):
    list_display = ('user', 'workspace_notifications', 'project_notifications', 'task_notifications',
                   'comment_notifications', 'mention_notifications')
    list_filter = ('workspace_notifications', 'project_notifications', 'task_notifications',
                  'comment_notifications', 'mention_notifications')
    search_fields = ('user__username', 'user__email')
    list_select_related = ('user',)
    fieldsets = (
        (_('User'), {
            'fields': ('user',)
        }),
        (_('Email Notifications'), {
            'fields': ('email_notifications',)
        }),
        (_('Web Notifications'), {
            'fields': ('workspace_notifications', 'project_notifications', 'task_notifications',
                      'comment_notifications', 'mention_notifications', 'document_notifications',
                      'vacancy_notifications', 'payment_notifications')
        }),
    )
    # raw_id_fields = ('user',)
