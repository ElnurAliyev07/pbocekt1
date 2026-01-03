from django.db.models import Q
from django.utils.dateparse import parse_date
from datetime import datetime

from apps.workspace.models import (
    Workspace,
    WorkspaceProject,
    Task,
    Subtask
)


class WorkspaceProjectRepository:
    DEFAULT_QS = WorkspaceProject.objects.all()
    
    def __init__(self):
        self.model = WorkspaceProject

    def get_by_workspace(self, workspace, qs=DEFAULT_QS):
        return qs.filter(Q(workspace__slug=workspace))