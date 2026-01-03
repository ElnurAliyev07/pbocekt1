from rest_framework import serializers

from apps.chat.models import TaskMessage
from api.user.serializers import UserListSerializer


class TaskMessageSerializer(serializers.ModelSerializer):
    user = UserListSerializer()
    class Meta:
        model = TaskMessage
        fields = '__all__'