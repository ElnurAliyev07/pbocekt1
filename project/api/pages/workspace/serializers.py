from rest_framework import serializers

from apps.pages.workspace_page.models import (
    ContactSection, HeroSection
)


class HeroSectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = HeroSection
        fields = "__all__"
        
        
        
class ContactSectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactSection
        fields = "__all__"