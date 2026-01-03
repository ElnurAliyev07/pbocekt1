from apps.chat.models.private_chat import PrivateMessage
from rest_framework import serializers


class PrivateMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrivateMessage
        fields = ['id', 'message', 'created_at', 'updated_at']





