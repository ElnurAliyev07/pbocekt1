from django.db import models
from django.contrib.auth import get_user_model
from django.urls import reverse_lazy

from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from utils.models.base_model import BaseModel
from utils.slugify.custom_slugify import custom_slugify
from utils.text.truncate_content import truncate

from utils.mixins.slug import SlugMixin

from .workspace import Workspace


User = get_user_model()

class WorkspaceProject(BaseModel, SlugMixin):
    slug_source_field = 'title'

    title = models.CharField(
        'Layihənin adı',
        max_length=200,
    )
    description = models.TextField(
        'Qısa təsvir',
        null=True, 
        blank=True
    )
    creator = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='workspace_projects',
        verbose_name='Layihəni yaratdı'
    )
    workspace = models.ForeignKey(
        Workspace,
        on_delete=models.CASCADE,
        related_name='workspace_projects',
        verbose_name='Virtual ofis'
    )

    class Meta:
        verbose_name = 'Layihə'
        verbose_name_plural = 'Layihələr'
        indexes = [models.Index(fields=['created'])]
        ordering = ('-created',)

    def clean(self):
        # Perform uniqueness check within the same workspace (case-insensitive)
        if WorkspaceProject.objects.filter(
            workspace=self.workspace,
            title__iexact=self.title
        ).exclude(id=self.id).exists():
            raise ValidationError(
                _("A project with this title already exists in this workspace.")
            )
    
    @property
    def members_count(self):
        if self.project_members:
            return self.project_members.count()
        return 0
    
    @property
    def tasks_count(self):
        return self.project_tasks.count()

    @property
    def truncated_description(self):
        return truncate(self.description)
    
    @property
    def workspace_and_project_members(self):
        members = set()

        if self.workspace.workspace_members.exists():
            for member in self.workspace.workspace_members.all():
                members.add(member.user)

        if self.project_members.exists():
            for member in self.project_members.all():
                if member not in members:
                    members.add(member.user)
        return list(members)


    def get_absolute_url(self):
        return reverse_lazy("project-detail", args=[self.id])

    def __str__(self) -> str:
        return self.title
