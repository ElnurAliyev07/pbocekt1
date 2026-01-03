import uuid

from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

from utils.models.base_model import BaseModel
from .membership_status import MembershipStatus
from .invitation_status import InvitationStatus
from . import WorkspaceProject

User = get_user_model()

class ProjectMember(BaseModel):
    email = models.EmailField(verbose_name=_("Email"), null = True, blank = True)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='project_members',
        verbose_name='İstifadəçi',
        null = True,
        blank = True
    )
    role = models.CharField(
        'Tutduğu rol',
        max_length=20,
        choices=MembershipStatus.choices,
        default=MembershipStatus.Member,
    )
    project = models.ForeignKey(
        WorkspaceProject,
        on_delete=models.CASCADE,
        related_name='project_members',
        verbose_name='Layihə'
    )
    invited_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name='project_invitations',
        verbose_name='Dəvət göndərən istifadəçi',
        null=True,
        blank=True,
    )
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, null = True)
    accepted_at = models.DateTimeField(null=True, blank=True)

    status = models.CharField(
        max_length=20,
        choices=InvitationStatus.choices,
        default=InvitationStatus.PENDING,
        verbose_name=_("Invitation Status"),
    )
    
    class Meta:
        verbose_name = 'Layihə üzvü'
        verbose_name_plural = 'Layihə üzvləri'
        unique_together = ('user', 'project')

    def __str__(self) -> str:
        return f'{self.project} => {self.role} => {self.user}'

    def save(self, *args, **kwargs):
        from .workspace_members import WorkspaceMember
        # Əvvəlki statusu tap
        if self.pk:
            old_instance = ProjectMember.objects.filter(pk=self.pk).first()
            old_status = old_instance.status if old_instance else None
        else:
            old_status = None

        super().save(*args, **kwargs)

        # Status ACCEPTED-ə dəyişibsə və WorkspaceMember yoxdursa, yaradılır
        if self.status == InvitationStatus.ACCEPTED and old_status != InvitationStatus.ACCEPTED:
            workspace = self.project.workspace
            if not WorkspaceMember.objects.filter(workspace=workspace, user=self.user).exists():
                WorkspaceMember.objects.create(
                    workspace=workspace,
                    user=self.user,
                    role=MembershipStatus.Member,
                    status=InvitationStatus.ACCEPTED,
                    source="project"  # buraya source ekle
                )