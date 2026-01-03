from django.db import models

from rest_framework.generics import (
    ListCreateAPIView, 
    RetrieveUpdateDestroyAPIView
)


from rest_framework.response import Response
from rest_framework import status
from rest_framework import permissions

from rest_framework import filters
from django_filters.rest_framework import DjangoFilterBackend

from drf_spectacular.utils import extend_schema

from utils.api.pagination.page_number_pagination import CustomPageNumberPagination
from utils.api.mixins.response import CustomResponseMixin

from ..serializers.workspace import (
    WorkspaceListSerializer,
    WorkspacePostSerializer,
)

from ..repositories.workspace import (
    WorkspaceRepository,
)
from ..filters.workspace import (
    WorkspaceFilter
)

from apps.workspace.models import (
    Workspace,
    WorkspaceMember
)


@extend_schema(tags=['Workspaces'])
class WorkspaceListCreateAPIView(ListCreateAPIView):
    serializer_class = WorkspaceListSerializer
    queryset = Workspace.objects.filter(is_banned=False)
    pagination_class = CustomPageNumberPagination
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_class = WorkspaceFilter

    search_fields = ['title', ]

    def get_serializer_class(self):
        if self.request.method == 'POST' :
            self.serializer_class = WorkspacePostSerializer
        return super().get_serializer_class()

    def get_queryset(self):
        user = self.request.user
        queryset = Workspace.objects.filter(workspace_members__user=user, workspace_members__status='accepted', is_banned=False).distinct()
        return queryset
    
    
@extend_schema(tags=['Workspaces'])
class WorkspaceRetrieveUpdateDestroyAPIView(CustomResponseMixin, RetrieveUpdateDestroyAPIView):
    serializer_class = WorkspacePostSerializer
    queryset = Workspace.objects.filter(is_banned=False)
    lookup_field = 'slug'
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'GET' :
            self.serializer_class = WorkspaceListSerializer
        return super().get_serializer_class()