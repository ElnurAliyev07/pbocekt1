from django_filters import rest_framework as filters
from apps.workspace.models import WorkspaceProject

class WorkspaceProjectFilter(filters.FilterSet):
    workspace_slug = filters.CharFilter(field_name="workspace__slug", lookup_expr="iexact")

    class Meta:
        model = WorkspaceProject
        fields = ["workspace_slug"]
