from django.db import models
from django.contrib.auth import get_user_model
from django.conf import settings

User = get_user_model()

class GroupChatRoom(models.Model):
    name = models.CharField(max_length=255)
    participants = models.ManyToManyField(User, related_name='chat_rooms')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_rooms')
    admins = models.ManyToManyField(User, related_name='administered_rooms', blank=True)
    avatar = models.ImageField(upload_to='group_chat_avatars/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    last_message_at = models.DateTimeField(auto_now=True)
    
    def can_access(self, user):
        return user in self.participants.all()

    def can_send_message(self, user):
        return self.is_active and user in self.participants.all()

    def is_user_banned(self, user):
        return self.banned_users.filter(user=user).exists()

    def is_admin(self, user):
        return user in self.admins.all() or user == self.created_by

    class Meta:
        ordering = ['-last_message_at']
        verbose_name = 'Qrup'
        verbose_name_plural = 'Qrup söhbətləri'

    def __str__(self):
        return self.name
    
    
    def get_avatar(self):
        if self.avatar: 
            return f"{settings.MEDIA_SITE_URL}{settings.MEDIA_URL}{self.avatar.name}"
        default_picture_url = f"{settings.MEDIA_SITE_URL}/static/images/profile/default.png"
        return default_picture_url

class BannedUser(models.Model):
    room = models.ForeignKey(GroupChatRoom, on_delete=models.CASCADE, related_name='banned_users')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    banned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='banned_users')
    banned_at = models.DateTimeField(auto_now_add=True)
    reason = models.TextField(blank=True)

    class Meta:
        unique_together = ('room', 'user')

class GroupMessage(models.Model):
    MESSAGE_TYPES = (
        ('message', 'Text Message'),
        ('image', 'Image Message'),
        ('file', 'File Message'),
        ('system', 'System Message'),
    )

    room = models.ForeignKey(GroupChatRoom, on_delete=models.CASCADE, related_name='messages')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    message_type = models.CharField(max_length=20, choices=MESSAGE_TYPES, default='message')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_read = models.BooleanField(default=False)
    read_by = models.ManyToManyField(User, related_name='read_messages', blank=True)
    reply_to = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='replies')
    file_url = models.URLField(blank=True, null=True)

    def mark_as_read(self, user):
        if user != self.user:
            self.read_by.add(user)
            if self.read_by.count() == self.room.participants.count() - 1:
                self.is_read = True
                self.save()

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'{self.user.username}: {self.message[:50]}'
