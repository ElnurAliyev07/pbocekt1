from rest_framework import serializers

from apps.workspace.models import WorkspaceCategory

class WorkspaceCategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = WorkspaceCategory
        fields = ("id", "name")