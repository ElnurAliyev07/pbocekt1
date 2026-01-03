import uuid

from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import ValidationError

from utils.models.base_model import BaseModel
from ..models import Workspace
from .membership_status import MembershipStatus
from .invitation_status import InvitationStatus

User = get_user_model()

class WorkspaceMemberQuerySet(models.QuerySet):
    def ordered_by_status(self):
        return self.order_by(models.Case(
            models.When(status=InvitationStatus.PENDING, then=0),
            default=1,
            output_field=models.IntegerField()
        ))

class WorkspaceMemberManager(models.Manager):
    def get_queryset(self):
        return WorkspaceMemberQuerySet(self.model, using=self._db)

    def ordered(self):
        return self.get_queryset().ordered_by_status()
    
class WorkspaceMember(BaseModel):
    email = models.EmailField(verbose_name=_("Email"), null = True, blank = True)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='workspace_members',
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
    workspace = models.ForeignKey(
        Workspace,
        on_delete=models.CASCADE,
        related_name='workspace_members',
        verbose_name='Virtual ofis'
    )
    invited_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name='workspace_invitations',
        verbose_name='Davetiyi gönderdiyiniz istifadəçi',
        null=True,
        blank=True,
    )
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    accepted_at = models.DateTimeField(null=True, blank=True)

    # Yeni Status sahəsi
    status = models.CharField(
        max_length=20,
        choices=InvitationStatus.choices,
        default=InvitationStatus.PENDING,
        verbose_name=_("Invitation Status"),
    )

    # source alanı eklendi
    SOURCE_CHOICES = [
        ('workspace', 'Workspace'),
        ('project', 'Project'),
        # Diğer kaynaklar eklenebilir
    ]
    source = models.CharField(
        max_length=32,
        blank=True,
        null=True,
        choices=SOURCE_CHOICES,
        default='workspace',
        verbose_name="Source",
        help_text="How this member was added (e.g. 'workspace', 'project')"
    )

    objects = WorkspaceMemberManager()


    class Meta:
        verbose_name = 'Virtual ofis üzvü'
        verbose_name_plural = 'Virtual ofis üzvləri'
        unique_together = (('user', 'workspace'), ('email', 'workspace'))  # İki kısıt ekleniyor


    def __str__(self) -> str:
        return f'{self.email}' if not self.user else f'{self.workspace} => {self.role} => {self.user}'
    
    def clean(self):
        super().clean()
        # Email mevcut kontrolü
        if self.email:
            existing_member = WorkspaceMember.objects.filter(
                workspace=self.workspace,
                email=self.email
            ).exclude(pk=self.pk)  # Kendi kaydını hariç tutar
            if existing_member.exists():
                raise ValidationError({
                    'email': _("Bu e-posta adresi zaten başka bir üye tərəfindən kullanılıyor.")
                })

    def save(self, *args, **kwargs):
        from . import ProjectMember  # Geçici olarak burada import edilir

        if self.pk:
            old_instance = WorkspaceMember.objects.filter(pk=self.pk).first()
            old_status = old_instance.status if old_instance else None
        else:
            old_status = None

       

        super().save(*args, **kwargs)

        if self.status == InvitationStatus.ACCEPTED and old_status != InvitationStatus.ACCEPTED:
            from . import WorkspaceProject  # Aynı şekilde WorkspaceProject için de burada import yapılabilir
            related_projects = WorkspaceProject.objects.filter(workspace=self.workspace)

            for project in related_projects:
                ProjectMember.objects.get_or_create(
                    user=self.user,
                    project=project,
                    defaults={
                        'email': self.email,
                        'role': self.role,
                        'invited_by': self.invited_by,
                        'status': InvitationStatus.ACCEPTED,
                    }
                )
