from .models import NotificationSetting


def should_notify_user(user, notification_type_code):
    """Check user notification settings to see if we should send this notification"""
    try:
        settings = user.notification_settings
        
        # Check web notifications are enabled
        if not settings.web_notifications:
            return False
            
        # Check specific notification type settings
        if notification_type_code.startswith('workspace_') and not settings.workspace_notifications:
            return False
        elif notification_type_code.startswith('project_') and not settings.project_notifications:
            return False
        elif notification_type_code.startswith('task_') and not settings.task_notifications:
            return False
        elif notification_type_code == 'comment_added' and not settings.comment_notifications:
            return False
        elif notification_type_code == 'mention' and not settings.mention_notifications:
            return False
        elif notification_type_code == 'document_shared' and not settings.document_notifications:
            return False
        elif notification_type_code == 'vacancy_created' and not settings.vacancy_notifications:
            return False
        elif notification_type_code.startswith('payment_') and not settings.payment_notifications:
            return False
            
        return True
    except NotificationSetting.DoesNotExist:
        # If user has no settings, default to sending notifications
        return True

