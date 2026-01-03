import json
from django.contrib.contenttypes.models import ContentType
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import Notification, NotificationType
from .serializers import NotificationSerializer
from utils.ws.date_time_helper import serialize_datetime


def create_notification(
    recipient, notification_type_code, title, message, 
    sender=None, workspace=None, content_object=None, url=None, notification_status=None
):
    """
    Create a notification and send it through WebSockets.
    
    Args:
        recipient: User who will receive the notification
        notification_type_code: Code from NotificationType model
        title: Notification title
        message: Notification message content
        sender: User who triggered the notification (optional)
        workspace: Related workspace (optional)
        content_object: Related object (project, task, etc) (optional)
        url: URL to redirect when notification is clicked (optional)
    
    Returns:
        Notification: The created notification object
    """
    try:
        notification_type = NotificationType.objects.get(code=notification_type_code)
    except NotificationType.DoesNotExist:
        # Create the notification type if it doesn't exist
        notification_type = NotificationType.objects.create(
            code=notification_type_code,
            description=notification_type_code.replace('_', ' ').capitalize()
        )
    
    # Prepare content type and object id if content_object is provided
    content_type = None
    object_id = None
    if content_object:
        content_type = ContentType.objects.get_for_model(content_object)
        object_id = content_object.id
    
    # Create notification
    notification = Notification.objects.create(
        recipient=recipient,
        notification_type=notification_type,
        notification_status=notification_status,
        sender=sender,
        workspace=workspace,
        content_type=content_type,
        object_id=object_id,
        title=title,
        message=message,
        url=url
    )
    
    # Send real-time notification through WebSocket
    send_notification_to_user(notification)
    
    return notification


def send_notification_to_user(notification):
    """
    Send a notification to a user through WebSockets.
    
    Args:
        notification: Notification object to send
    
    Sends a WebSocket message to the user's notification group with the
    serialized notification data. The message is of type "new_notification".
    """
    channel_layer = get_channel_layer()
    notification_group_name = f"notifications_{notification.recipient.id}"
    
    # Serialize the notification
    serializer = NotificationSerializer(notification)
    
    # Send to the user's notification group
    async_to_sync(channel_layer.group_send)(
        notification_group_name,
        {
            "type": "notification_message",
            "message": {
                "type": "new_notification",
                "notification": serialize_datetime(serializer.data)
            }
        }
    )


def create_bulk_notifications(
    recipients, notification_type_code, title, message, 
    sender=None, workspace=None, content_object=None, url=None
):
    """
    Create notifications for multiple recipients at once.
    
    Args:
        recipients: List of User objects
        notification_type_code: Code from NotificationType model
        title: Notification title
        message: Notification message content
        sender: User who triggered the notification (optional)
        workspace: Related workspace (optional)
        content_object: Related object (project, task, etc) (optional)
        url: URL to redirect when notification is clicked (optional)
    
    Returns:
        List[Notification]: List of created notification objects
    """
    notifications = []
    for recipient in recipients:
        notification = create_notification(
            recipient=recipient,
            notification_type_code=notification_type_code,
            title=title,
            message=message,
            sender=sender,
            workspace=workspace,
            content_object=content_object,
            url=url
        )
        notifications.append(notification)
    
    return notifications
