from rest_framework.generics import  ListAPIView

from drf_spectacular.utils import extend_schema
from apps.workspace.models.workspace_category import WorkspaceCategory
from ..serializers.workspace_category import WorkspaceCategorySerializer



@extend_schema(tags=['Workspaces'])
class WorkspaceCategoryListAPIView(ListAPIView):
    serializer_class = WorkspaceCategorySerializer
    queryset = WorkspaceCategory.objects.all()