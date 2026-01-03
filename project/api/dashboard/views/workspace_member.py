from django.db import models
from django.shortcuts import get_object_or_404

from rest_framework.generics import (
    ListCreateAPIView, 
    CreateAPIView,
    UpdateAPIView,
    ListAPIView,
    RetrieveAPIView,
    RetrieveUpdateDestroyAPIView    
)
from rest_framework.views import APIView

from rest_framework.response import Response
from rest_framework import status
from rest_framework import permissions
from rest_framework import filters


from django_filters.rest_framework import DjangoFilterBackend

from drf_spectacular.utils import extend_schema

from utils.api.pagination.page_number_pagination import CustomPageNumberPagination
from utils.api.mixins.response import CustomResponseMixin


from ..serializers.workspace_member import (
    WorkspaceMemberListSerializer
)


from apps.workspace.models import (
    Workspace,
    WorkspaceMember,
    MembershipStatus,
    InvitationStatus
)
from rest_framework.viewsets import ModelViewSet

from rest_framework.generics import CreateAPIView
from rest_framework.response import Response
from rest_framework import status
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.contrib.auth import get_user_model

from apps.notifications.services import create_notification
from apps.notifications.models import NotificationType, Notification
from apps.notifications.utils import should_notify_user
from django.utils.translation import gettext_lazy as _

User = get_user_model()


from ..serializers.workspace_member import WorkspaceMemberPostSerializer

@extend_schema(tags=['Workspaces'])
class WorkspaceMemberListView(ListCreateAPIView):
    serializer_class = WorkspaceMemberListSerializer
    queryset = WorkspaceMember.objects.all().order_by("-pk")
    # repo = WorkspaceRepository
    pagination_class = CustomPageNumberPagination
    permission_classes = [permissions.IsAuthenticated]
    # filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    # filterset_class = WorkspaceFilter

    # search_fields = ['title', ]

    def get_queryset(self):
        workspace = get_object_or_404(Workspace, slug = self.kwargs.get("slug"))

        return self.queryset.filter(workspace = workspace)


@extend_schema(tags=['Workspaces'])
class WorkspaceMemberListUpdateDeleteView(CustomResponseMixin, RetrieveUpdateDestroyAPIView):
    serializer_class = WorkspaceMemberPostSerializer
    queryset = WorkspaceMember.objects.all()
   
    
@extend_schema(tags=['Workspaces'])
class WorkspaceInvitationDetailView(RetrieveAPIView):
    serializer_class = WorkspaceMemberListSerializer
    queryset = WorkspaceMember.objects.all()
    lookup_field = 'token'
    
    # def get_queryset(self):
    #     queryset = super().get_queryset()
    #     # 'user' alanı None ise göster, yoksa göstermeyin
    #     return queryset.filter(user=None)
    
@extend_schema(tags=['Workspaces'])
class WorkspaceSendInvitationView(CreateAPIView):
    queryset = WorkspaceMember.objects.all()
    serializer_class = WorkspaceMemberPostSerializer
    permission_classes = [permissions.IsAuthenticated,]
    
    def perform_create(self, serializer):
        # Davetiyeyi oluştur
        email = serializer.validated_data.get('email')

        user = User.objects.filter(email=email).first()

        invitation = serializer.save(invited_by=self.request.user, user=user)

        # Davetiye linkini oluştur
        invitation_link = f"{settings.FRONTEND_URL}/workspaces/invitations/{invitation.token}/"

        # E-posta gönder
        send_mail(
            subject="You're invited to join a workspace",
            message=f"Click the link to join: {invitation_link}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[invitation.email],
        )
        if should_notify_user(user, NotificationType.WORKSPACE_INVITATION):
                create_notification(
                    recipient=user,
                    notification_type_code=NotificationType.WORKSPACE_INVITATION,
                    notification_status='pending',
                    title=_("Yeni virtual ofis dəvəti"),
                    message=_(f"@{self.request.user.email} tərəfindən virtual ofis dəvəti: '{invitation.workspace.title}'"),
                    sender=self.request.user,
                    content_object=invitation,
                )

        return Response({"message": "Invitation sent successfully"}, status=status.HTTP_201_CREATED)
    


@extend_schema(tags=['Workspaces'])
class WorkspaceAcceptInvitationView(UpdateAPIView):
    queryset = WorkspaceMember.objects.all()
    serializer_class = WorkspaceMemberPostSerializer
    lookup_field = 'token'
    
    def perform_update(self, serializer):
        # Eğer kullanıcı authenticated değilse `None`, aksi halde `self.request.user` gönderilir

        serializer.save(accepted_at=timezone.now(), user=self.request.user if self.request.user.is_authenticated else None)


@extend_schema(tags=['Workspaces'])
class WorkspaceAcceptInvitationByIDView(UpdateAPIView):
    queryset = WorkspaceMember.objects.all()
    serializer_class = WorkspaceMemberPostSerializer
    lookup_field = 'id' 
    
    def perform_update(self, serializer):
        # Eğer kullanıcı authenticated değilse `None`, aksi halde `self.request.user` gönderilir
        invitation = self.get_object()
        
        if invitation.user:
            notification = Notification.objects.filter(object_id=invitation.id).first()
            
            if notification:
                notification.notification_status = 'completed'
                notification.is_read = True
                notification.save() 
        
        serializer.save(accepted_at=timezone.now(), user=self.request.user if self.request.user.is_authenticated else None)