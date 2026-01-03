from django.db.models import Q
from django.utils.dateparse import parse_date
from datetime import datetime

from apps.workspace.models import (
    Workspace,
    WorkspaceProject,
    Task,
    Subtask
)

class WorkspaceRepository:
    DEFAULT_QS = Workspace.objects.filter(is_banned=False).order_by('-created')
    
    def __init__(self):
        self.model = Workspace

    def get_by_creator(self, creator, qs=DEFAULT_QS):
        return qs.filter(Q(creator__slug=creator))