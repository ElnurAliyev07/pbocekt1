from rest_framework import serializers
from apps.data.models import DataProfession, DataLanguage, DataUser, File
from utils.api.serialiers.base_64 import Base64FileField

class StringOrCreateRelatedField(serializers.RelatedField):
    """
    A custom field to handle both existing and new string-based relations.
    """
    def to_internal_value(self, data):
        if not isinstance(data, str):
            raise serializers.ValidationError("This field accepts only string values.")
        
        # Try to get the object, or create it
        obj, created = self.get_queryset().get_or_create(title=data)
        return obj

    def to_representation(self, value):
        return value.title


class DataProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataProfession
        fields = ['id', 'title']


class DataLanguageSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataLanguage
        fields = ['id', 'title']


class DataUserSerializer(serializers.ModelSerializer):
    professions = StringOrCreateRelatedField(
        many=True, queryset=DataProfession.objects.all(), required=False
    )
    languages = StringOrCreateRelatedField(
        many=True, queryset=DataLanguage.objects.all(), required=False
    )
    file = Base64FileField(required=False)

    class Meta:
        model = DataUser
        fields = [
            'id', 'full_name', 'email', 'phone', 'professions', 'education',
            'experience', 'price', 'languages', 'portfolio', 'file', 'message'
        ]

    def create(self, validated_data):
        # Extract Many-to-Many fields
        professions = validated_data.pop('professions', [])
        languages = validated_data.pop('languages', [])

        # Create DataUser instance
        data_user = DataUser.objects.create(**validated_data)

        # Associate Many-to-Many relationships
        data_user.professions.set(professions)
        data_user.languages.set(languages)

        return data_user



class FileSerializer(serializers.ModelSerializer):
    class Meta:
        model = File
        fields = ['id', 'file'] 