from django.shortcuts import get_object_or_404

from rest_framework.generics import (
    ListCreateAPIView, 
    RetrieveUpdateDestroyAPIView,
)

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions, filters

from django_filters.rest_framework import DjangoFilterBackend

from drf_spectacular.utils import extend_schema

from utils.api.pagination.page_number_pagination import CustomPageNumberPagination
from utils.api.mixins.response import CustomResponseMixin

from ..serializers.project import (
    ProjectListSerializer,
    ProjectPostSerializer,
    ProjectPutSerializer,
)

from ..filters.project import WorkspaceProjectFilter

from apps.workspace.models import (
    WorkspaceProject,
    Workspace
)


@extend_schema(tags=['Projects'])
class ProjectListCreateAPIView(ListCreateAPIView):
    serializer_class = ProjectListSerializer
    queryset = WorkspaceProject.objects.all()
    pagination_class = CustomPageNumberPagination
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_class = WorkspaceProjectFilter

    search_fields = ['title', ]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ProjectPostSerializer
        return super().get_serializer_class()

    def get_queryset(self):
        workspace_slug = self.request.query_params.get("workspace_slug")
        workspace = get_object_or_404(Workspace, slug=workspace_slug)
        user = self.request.user
        # Only show projects where the user is a member
        return self.queryset.filter(
            workspace=workspace,
            project_members__user=user
        ).distinct()

    def get_serializer_context(self):
        # Add slug to the serializer context
        context = super().get_serializer_context()
        context['slug'] = self.kwargs.get("slug")
        return context


@extend_schema(tags=['Projects'])
class ProjectRetrieveUpdateDestroyAPIView(CustomResponseMixin, RetrieveUpdateDestroyAPIView):
    serializer_class = ProjectListSerializer
    queryset = WorkspaceProject.objects.all()
    lookup_field = 'slug'

    def get_serializer_class(self):
        if self.request.method == 'PUT':
            return ProjectPutSerializer
        if self.request.method == 'POST':
            return ProjectPostSerializer
        return super().get_serializer_class()