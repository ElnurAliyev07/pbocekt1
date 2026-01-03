from rest_framework import serializers
from apps.documents.models import File

from api.user.serializers import UserListSerializer


class FileSerializer(serializers.ModelSerializer):
    class Meta:
        model = File
        fields = ('id', 'title','file', 'mime_type', 'size', 'created', 'updated')



class FileListSerializer(serializers.ModelSerializer):
    user = UserListSerializer()
    
    class Meta:
        model = File
        fields = ('id', 'title','file', 'mime_type', 'size', 'created', 'updated', 'user', 'related_object_display')


class FilePostSerializer(serializers.ModelSerializer):

    class Meta:
        model = File
        fields = ('file', 'user')
