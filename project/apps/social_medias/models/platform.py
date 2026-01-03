from django.db import models
from django.utils.translation import gettext_lazy as _

class SocialMediaPlatform(models.TextChoices):
    FACEBOOK = 'facebook', _('Facebook')
    INSTAGRAM = 'instagram', _('Instagram')
    TIKTOK = 'tiktok', _('TikTok')
    YOUTUBE = 'youtube', _('YouTube')
