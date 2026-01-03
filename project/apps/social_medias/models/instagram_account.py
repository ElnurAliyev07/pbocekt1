from utils.models.base_model import BaseModel

from django.db import models


class InstagramAccount(models.Model):
    account = models.OneToOneField('social_medias.SocialAccount', on_delete=models.CASCADE, related_name='instagram_account', null=True)
    username = models.CharField(max_length=100)
    display_name = models.CharField(max_length=200, null=True, blank=True)
    access_token = models.TextField(null=True, blank=True)
    refresh_token = models.TextField(null=True, blank=True)
    token_expires_at = models.DateTimeField(null=True, blank=True)

    business_account_id = models.CharField(max_length=100, null=True, blank=True)
    followers_count = models.IntegerField(default=0)
    media_count = models.IntegerField(default=0)
    biography = models.TextField(null=True, blank=True)
    profile_picture_url = models.TextField(null=True, blank=True)


    def __str__(self) -> str:
        return self.username