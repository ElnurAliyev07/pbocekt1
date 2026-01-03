from random import choices
from django.db import models
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.utils.translation import gettext_lazy as _
from apps.workspace.models import Workspace
from django.contrib.auth import get_user_model

User = get_user_model()

class NotificationType(models.Model):
    """Model to define different types of notifications"""
    WORKSPACE_CREATED = 'workspace_created'
    WORKSPACE_UPDATED = 'workspace_updated'
    WORKSPACE_INVITATION = 'workspace_invitation'
    PROJECT_CREATED = 'project_created'
    PROJECT_UPDATED = 'project_updated'
    TASK_CREATED = 'task_created'
    TASK_UPDATED = 'task_updated'
    TASK_ASSIGNED = 'task_assigned'
    SUBTASK_CREATED = 'subtask_created'
    SUBTASK_UPDATED = 'subtask_updated'
    COMMENT_ADDED = 'comment_added'
    MENTION = 'mention'
    DOCUMENT_SHARED = 'document_shared'
    VACANCY_CREATED = 'vacancy_created'
    FREELANCER_HIRED = 'freelancer_hired'
    PAYMENT_RECEIVED = 'payment_received'

    PACKAGE_INVITATION = 'package_invitation'
    PACKAGE_READY = 'package_ready'
    
    NOTIFICATION_CHOICES = (
        (WORKSPACE_CREATED, _('Workspace Created')),
        (WORKSPACE_UPDATED, _('Workspace Updated')),
        (WORKSPACE_INVITATION, _('Workspace Invitation')),
        (PROJECT_CREATED, _('Project Created')),
        (PROJECT_UPDATED, _('Project Updated')),
        (TASK_CREATED, _('Task Created')),
        (TASK_UPDATED, _('Task Updated')),
        (TASK_ASSIGNED, _('Task Assigned')),
        (SUBTASK_CREATED, _('Subtask Created')),
        (SUBTASK_UPDATED, _('Subtask Updated')),
        (COMMENT_ADDED, _('Comment Added')),
        (MENTION, _('Mention')),
        (DOCUMENT_SHARED, _('Document Shared')),
        (VACANCY_CREATED, _('Vacancy Created')),
        (FREELANCER_HIRED, _('Freelancer Hired')),
        (PAYMENT_RECEIVED, _('Payment Received')),
        (PACKAGE_INVITATION, _('Package Invitation')),
        (PACKAGE_READY, _('Package Ready')),
    )

    code = models.CharField(max_length=50, choices=NOTIFICATION_CHOICES, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.get_code_display()


class Notification(models.Model):
    """Main notification model to store all notifications"""
    NOTIFICATION_CHOICES = (
        ('pending', _('Pending')),
        ('completed', _('Comleted')),
    )
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.ForeignKey(NotificationType, on_delete=models.CASCADE)
    notification_status = models.CharField(max_length=100, choices=NOTIFICATION_CHOICES, null=True, blank=True)
    sender = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='sent_notifications')
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, null=True, blank=True)
    
    # For linking to any model (project, task, etc.)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, null=True, blank=True)
    object_id = models.PositiveIntegerField(null=True, blank=True)
    content_object = GenericForeignKey('content_type', 'object_id')
    
    title = models.CharField(max_length=255)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    url = models.CharField(max_length=255, blank=True, null=True) # URL to redirect when clicked
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', '-created_at']),
            models.Index(fields=['is_read']),
        ]

    def __str__(self):
        return f"{self.notification_type} - {self.recipient.username}"

    def mark_as_read(self):
        if not self.is_read:
            self.is_read = True
            self.save(update_fields=['is_read', 'updated_at'])


class NotificationSetting(models.Model):
    """User notification preferences"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='notification_settings')
    email_notifications = models.BooleanField(default=True)
    push_notifications = models.BooleanField(default=True)
    web_notifications = models.BooleanField(default=True)
    
    # Specific notification type settings
    workspace_notifications = models.BooleanField(default=True)
    project_notifications = models.BooleanField(default=True)
    task_notifications = models.BooleanField(default=True)
    comment_notifications = models.BooleanField(default=True)
    mention_notifications = models.BooleanField(default=True)
    document_notifications = models.BooleanField(default=True)
    vacancy_notifications = models.BooleanField(default=True)
    payment_notifications = models.BooleanField(default=True)

    def __str__(self):
        return f"Notification Settings for {self.user.username}"
