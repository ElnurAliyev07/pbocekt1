from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

class PrivateChatRoom(models.Model):
    user1 = models.ForeignKey(User, on_delete=models.CASCADE, related_name='private_chats_as_user1')
    user2 = models.ForeignKey(User, on_delete=models.CASCADE, related_name='private_chats_as_user2')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    last_message_at = models.DateTimeField(auto_now=True)
    
    def can_access(self, user):
        return user in [self.user1, self.user2]

    def can_send_message(self, user):
        return self.is_active and self.can_access(user)

    def is_user_blocked(self, user):
        return self.blocked_users.filter(user=user).exists()

    class Meta:
        unique_together = ('user1', 'user2')
        ordering = ['-last_message_at']
        verbose_name = 'Şəxsi söhbət'
        verbose_name_plural = 'Şəxsi söhbətlər'

    def __str__(self):
        return f'Chat between {self.user1.username} and {self.user2.username}'

class BlockedUser(models.Model):
    room = models.ForeignKey(PrivateChatRoom, on_delete=models.CASCADE, related_name='blocked_users')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    blocked_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blocked_users')
    blocked_at = models.DateTimeField(auto_now_add=True)
    reason = models.TextField(blank=True)

    class Meta:
        unique_together = ('room', 'user')

class PrivateMessage(models.Model):
    MESSAGE_TYPES = (
        ('message', 'Text Message'),
        ('image', 'Image Message'),
        ('file', 'File Message'),
    )

    room = models.ForeignKey(PrivateChatRoom, on_delete=models.CASCADE, related_name='messages')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    message_type = models.CharField(max_length=20, choices=MESSAGE_TYPES, default='message')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    reply_to = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='replies')
    file_url = models.URLField(blank=True, null=True)

    def mark_as_read(self, user):
        if user != self.user and not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save()

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'{self.user.username}: {self.message[:50]}'
