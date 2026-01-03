from django.db import models
from django.shortcuts import get_object_or_404
from django.core.mail import send_mail

from django.conf import settings


from django.utils import timezone

from rest_framework.generics import (
    ListCreateAPIView, 
    RetrieveUpdateDestroyAPIView,
    RetrieveAPIView,
    CreateAPIView,
    UpdateAPIView
)

from rest_framework import filters

from rest_framework.response import Response
from rest_framework import status
from rest_framework import permissions


from django_filters.rest_framework import DjangoFilterBackend

from drf_spectacular.utils import extend_schema

from utils.api.pagination.page_number_pagination import CustomPageNumberPagination
from utils.api.mixins.response import CustomResponseMixin


from ..serializers.project_member import (
    ProjectMemberListSerializer,
    ProjectMemberPostSerializer
)


from ..filters.workspace import (
    WorkspaceFilter
)

from apps.workspace.models import (
    WorkspaceProject,
    ProjectMember
)




@extend_schema(tags=['Projects'])
class ProjectMemberListView(ListCreateAPIView):
    serializer_class = ProjectMemberListSerializer
    queryset = ProjectMember.objects.all().order_by("-pk")
    # repo = WorkspaceRepository
    pagination_class = CustomPageNumberPagination
    permission_classes = [permissions.IsAuthenticated]
    # filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    # filterset_class = WorkspaceFilter

    # search_fields = ['title', ]

    def get_queryset(self):
        project = get_object_or_404(WorkspaceProject, slug = self.kwargs.get("slug"))

        return self.queryset.filter(project = project)
  
  

@extend_schema(tags=['Projects'])
class ProjectMemberListUpdateDeleteView(CustomResponseMixin, RetrieveUpdateDestroyAPIView):
    serializer_class = ProjectMemberPostSerializer
    queryset = ProjectMember.objects.all()
    

@extend_schema(tags=['Projects'])
class ProjectInvitationDetailView(RetrieveAPIView):
    serializer_class = ProjectMemberListSerializer
    queryset = ProjectMember.objects.all()
    lookup_field = 'token'
    
    def get_queryset(self):
        queryset = super().get_queryset()
        # 'user' alanı None ise göster, yoksa göstermeyin
        return queryset.filter(user=None)


@extend_schema(tags=['Projects'])
class ProjectSendInvitationView(CreateAPIView):
    queryset = ProjectMember.objects.all()
    serializer_class = ProjectMemberPostSerializer
    permission_classes = [permissions.IsAuthenticated,]
    
    def perform_create(self, serializer):
        # Davetiyeyi oluştur
        invitation = serializer.save(invited_by=self.request.user)

        # Davetiye linkini oluştur
        invitation_link = f"{settings.FRONTEND_URL}/projects/invitations/{invitation.token}/"

        # E-posta gönder
        send_mail(
            subject="You're invited to join a project",
            message=f"Click the link to join: {invitation_link}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[invitation.email],
        )

        return Response({"message": "Invitation sent successfully"}, status=status.HTTP_201_CREATED)
    

@extend_schema(tags=['Projects'])
class ProjectAcceptInvitationView(UpdateAPIView):
    queryset = ProjectMember.objects.all()
    serializer_class = ProjectMemberPostSerializer
    lookup_field = 'token'
    
    def perform_update(self, serializer):
        # Eğer kullanıcı authenticated değilse `None`, aksi halde `self.request.user` gönderilir
        serializer.save(accepted_at=timezone.now(), user=self.request.user if self.request.user.is_authenticated else None)