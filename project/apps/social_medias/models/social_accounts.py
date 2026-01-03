from django.db import models

from django.contrib.auth import get_user_model

from .platform import SocialMediaPlatform

User = get_user_model()


class SocialAccount(models.Model):
 
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('expired', 'Token Expired'),
        ('error', 'Error'),
        ('disconnected', 'Disconnected'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='social_accounts', null=True, blank=True)
    planning = models.ForeignKey('workspace.Planning', on_delete = models.SET_NULL, null = True, blank=True, related_name='social_accounts')
    platform = models.CharField(max_length=20, choices=SocialMediaPlatform.choices)
    platform_user_id = models.CharField(max_length=100)  # sadece eşleşme için
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'platform', 'platform_user_id']

    def __str__(self):
        return f"{self.platform} - {self.user if self.user else ''}"
