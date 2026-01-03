from django.db import models
from django.contrib.auth import get_user_model
from django.urls import reverse_lazy
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from utils.models.base_model import BaseModel
from utils.slugify.custom_slugify import custom_slugify
from utils.text.truncate_content import truncate

from utils.mixins.slug import SlugMixin

from .workspace_category import WorkspaceCategory
from .invitation_status import InvitationStatus

User = get_user_model()


class Workspace(BaseModel, SlugMixin):
    class WorkspaceStatus(models.TextChoices):
        PERSONAL = 'personal', _('Şəxsi')  # Şəxsi
        PUBLIC = 'public', _('Hər kəsə açıq')  # Hər kəsə açıq
        
    slug_source_field = 'title'
    
    title = models.CharField(
        'Virtual ofisin adı', 
        max_length = 20, 
    )
    description = models.TextField(
        'Qısa təsvir',
        null = True, 
        blank = True
    )
    category = models.ForeignKey(
        WorkspaceCategory,
        on_delete=models.CASCADE, 
        related_name='workspaces',
        verbose_name='Kateqoriya',
        null = True,
        blank = True
    )
   
        
    status = models.CharField(
        max_length=10,
        choices=WorkspaceStatus.choices,
        default=WorkspaceStatus.PERSONAL
    )

    creator = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='creator_workspaces',
        verbose_name='Virtual ofis yaratdı'
    )
    slug = models.SlugField(
        "Link adı",
        help_text="Bu qismi boş buraxın. Avtomatik doldurulacaq.",
        null=True, blank=True        
    )
    is_banned = models.BooleanField(
        'Banned',
        default=False)


    class Meta:
        verbose_name = 'Virtual ofis'
        verbose_name_plural = 'Virtual ofis'
        # unique_together = ('title', 'creator')
        indexes = [models.Index(fields=['created'])]
        ordering = ('-created',)
    
    @property
    def workspace_project_count(self):
        if self.workspace_projects:
            return self.workspace_projects.count()
        return 0
    
    @property
    def members_count(self):
        if self.workspace_members:
            return self.workspace_members.filter(status=InvitationStatus.ACCEPTED).count()
        return 0

    
    @property
    def tasks_count(self):
        workspace_tasks_count = 0
        if self.workspace_projects:
            for project in self.workspace_projects.all():
                if project:
                        workspace_tasks_count += project.project_tasks.count()
            return workspace_tasks_count
        return workspace_tasks_count
    
    @property
    def truncated_description(self):
        return truncate(self.description)

    def clean(self):
        # Case-insensitive uniqueness check for the title
        if Workspace.objects.filter(title__iexact=self.title).exclude(id=self.id).exists():
            raise ValidationError("This title already exists. Please choose a different one.")

    def get_absolute_url(self):
        return reverse_lazy("workspace-detail", args=[self.id])

    def __str__(self) -> str:
        return self.title