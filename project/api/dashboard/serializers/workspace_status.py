from rest_framework import serializers

class WorkspaceStatusSerializer(serializers.Serializer):
    value = serializers.CharField()  # Status değeri
    display_name = serializers.CharField()  # Açıklayıcı isim (Türkçe veya İngilizce)
