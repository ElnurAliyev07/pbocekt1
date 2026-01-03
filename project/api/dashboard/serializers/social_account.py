from rest_framework import serializers
from apps.social_medias.models import SocialAccount, InstagramAccount


class InstagramAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = InstagramAccount
        fields = ['username', 'display_name', 'access_token', 'refresh_token', 'token_expires_at', 'business_account_id', 'followers_count', 'media_count', 'biography', 'profile_picture_url']



class SocialAccountSerializer(serializers.ModelSerializer):
    instagram_account = InstagramAccountSerializer()
    class Meta:
        model = SocialAccount
        fields = ['id', 'user', 'platform', 'status', 'created_at', 'updated_at', 'instagram_account']



class InstagramSocialAccountCreateSerializer(serializers.ModelSerializer):
    instagram_account = InstagramAccountSerializer()
    class Meta:
        model = SocialAccount
        fields = ['platform', 'platform_user_id', 'planning', 'instagram_account']

    def create(self, validated_data):
        # Instagram account verilerini al
        instagram_data = validated_data.pop('instagram_account')
        
        # SocialAccount oluştur
        social_account = SocialAccount.objects.create(
            platform='instagram',  # Platform her zaman instagram olacak
            planning=validated_data.get('planning'),
            platform_user_id=validated_data.get('platform_user_id')
        )
        
        # InstagramAccount oluştur ve SocialAccount ile ilişkilendir
        InstagramAccount.objects.create(
            account=social_account,
            **instagram_data
        )
        
        return social_account