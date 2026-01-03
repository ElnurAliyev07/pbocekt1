from rest_framework import serializers
from apps.portfolio.models import Portfolio, PortfolioMedia

from utils.api.serialiers.base_64 import Base64FileField

class UserPortfolioMediaSerializer(serializers.ModelSerializer):
    class Meta:
        model = PortfolioMedia
        fields = ['id', 'image', 'is_main', 'uploaded_at']

class UserPortfolioSerializer(serializers.ModelSerializer):
    medias = UserPortfolioMediaSerializer(many=True, read_only=True)
    class Meta:
        model = Portfolio
        fields = ['id', 'user', 'title', 'description', 'link', 'created_at', 'updated_at', 'medias']



class PortfolioMediaCreateSerializer(serializers.ModelSerializer):
    image = Base64FileField()

    class Meta:
        model = PortfolioMedia
        fields = ['image', 'is_main']

class PortfolioCreateSerializer(serializers.ModelSerializer):
    medias = PortfolioMediaCreateSerializer(many=True, required=False)

    class Meta:
        model = Portfolio
        fields = ['id', 'title', 'description', 'link', 'created_at', 'updated_at', 'medias']

    def create(self, validated_data):
        medias_data = validated_data.pop('medias', [])
        portfolio = Portfolio.objects.create(**validated_data)
        for media_data in medias_data:
            PortfolioMedia.objects.create(portfolio=portfolio, **media_data)
        return portfolio


class PortfolioUpdateSerializer(serializers.ModelSerializer):
    medias = PortfolioMediaCreateSerializer(many=True, required=False)

    class Meta:
        model = Portfolio
        fields = ['id', 'title', 'description', 'link', 'created_at', 'updated_at', 'medias']
        read_only_fields = ['created_at', 'updated_at']

    def update(self, instance, validated_data):
        medias_data = validated_data.pop('medias', None)

        # Portfolio ana alanlarını güncelle
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if medias_data is not None:
            # Mevcut medya kayıtlarını sil
            instance.medias.all().delete()
            # Yeni medya kayıtlarını oluştur
            for media_data in medias_data:
                PortfolioMedia.objects.create(portfolio=instance, **media_data)

        return instance

