from rest_framework import serializers

from apps.workspace.models.profession import Profession


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = '__all__'