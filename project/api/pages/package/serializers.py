from rest_framework import serializers

from apps.package.models import (
    HeroSection
)


class HeroSectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = HeroSection
        fields = "__all__"
        
        