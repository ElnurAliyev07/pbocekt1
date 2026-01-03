from rest_framework import serializers

class PlatformSerializer(serializers.Serializer):
    value = serializers.CharField()  # Status değeri
    display_name = serializers.CharField()  # Açıklayıcı isim (Türkçe veya İngilizce)
