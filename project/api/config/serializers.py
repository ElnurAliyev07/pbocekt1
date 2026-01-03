from rest_framework import serializers
from django.conf import settings

from apps.core.models import SiteSettings


class SiteSettingsSerializer(serializers.ModelSerializer):
    logo = serializers.SerializerMethodField()
    favicon = serializers.SerializerMethodField()
    
    class Meta:
        model = SiteSettings
        fields = "__all__"
    
    def get_logo(self, obj):
        if obj.logo:
            return f"{settings.MEDIA_SITE_URL}{settings.MEDIA_URL}{obj.logo.name}"
        return None
    
    def get_favicon(self, obj):
        if obj.favicon:
            return f"{settings.MEDIA_SITE_URL}{settings.MEDIA_URL}{obj.favicon.name}"
        return None