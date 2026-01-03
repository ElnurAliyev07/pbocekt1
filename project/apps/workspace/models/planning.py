from enum import unique
from django.db import models

from django.contrib.auth import get_user_model
from django.utils import tree
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import ValidationError

from utils.models.base_model import BaseModel

from utils.constants.choices import (
    PLATFORM_CONTENT_TYPES,
    PLATFORM_CONTENT_TYPES_ALL,
)

from apps.workspace.models import WorkspaceProject
from apps.workspace.models.profession import Profession

from apps.social_medias.models import SocialMediaPlatform, SocialAccount


User = get_user_model()

   
   
class Planning(BaseModel):
    """Planning model"""
    customer = models.ForeignKey(User, related_name='plannings', on_delete=models.SET_NULL, null = True, blank = True)
    project = models.OneToOneField(WorkspaceProject, related_name='planning', on_delete=models.SET_NULL, null = True)
    controller = models.ForeignKey(User, related_name='control_plannings', on_delete=models.SET_NULL, null = True, blank = True)
    # statuses = models.ManyToManyField(PlanningStatus, related_name='plannings')
    
    
    class Meta:
        verbose_name = "Planning"
        verbose_name_plural = "Plannings"   
        
    def __str__(self):
        return f"{self.customer} - {self.project}"
        

    
class PlanningPostType(BaseModel):
    title = models.CharField(max_length = 255)
    
    class Meta:
        verbose_name = "Planning Post Type"
        verbose_name_plural = "Planning Post Types"
        
    def __str__(self):
        return f"{self.title}"
    

class PlanningPostStatus(models.TextChoices):
    TODO = 'todo', _('Edilməli')
    SCHEDULED = 'scheduled', _('Planlanıb')
    PUBLISHED = 'published', _('Paylaşılıb')
    FAILED = 'failed', _('Paylaşılmadı')
    CANCELLED = 'cancelled', _('Ləğv olunub')

    
class PlanningPost(BaseModel):
    type = models.ForeignKey(PlanningPostType, related_name = "planning_posts", on_delete = models.SET_NULL, null=True)
    planning = models.ForeignKey(Planning, related_name = "planning_posts", on_delete = models.SET_NULL, null=True)
    content = models.TextField(null = True, blank = True)
    date = models.DateTimeField()
    # status = models.ForeignKey(PlanningStatus, related_name='planning_posts', on_delete=models.SET_NULL, null=True)
    status = models.CharField(
        max_length=20,
        choices=PlanningPostStatus.choices,
        default=PlanningPostStatus.TODO,
        verbose_name=_('Status')
    )
    
    # Status geçmişi için
    status_changed_at = models.DateTimeField(auto_now=True)
    status_changed_by = models.ForeignKey(
        User,
        related_name='post_status_changes',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    is_publishable = models.BooleanField(default=False)
        
    class Meta:
        verbose_name = "Planning Post"
        verbose_name_plural = "Planning Posts"
        ordering = ['date', ]

    
    def __str__(self):
        return f"{self.type} - {self.date}"
    
    # from apps.reserve.models.post import Post

    @property
    def is_reserved(self):
        # return Post.objects.filter(reserved_post = self).exists()
        return hasattr(self, 'reserved_post') and self.reserved_post is not None
    

class PlanningPostPlatformIntent(BaseModel):
    """Bir PlanningPost'un hangi platformlarda yayınlanacağını belirtir"""
    planning_post = models.ForeignKey(
        PlanningPost, 
        related_name='platform_intents',
        on_delete=models.CASCADE
    )
    platform = models.CharField(
        max_length=20,
        choices=SocialMediaPlatform.choices,
        null=True
    )
    content_type = models.CharField(
        max_length=20,
        choices=PLATFORM_CONTENT_TYPES_ALL,
        help_text="Platform için uygun içerik türü (ör. Instagram Story, Facebook Post)"
    )
    scheduled_date = models.DateTimeField(null = True, blank = True)
    
    
    def clean(self):
        valid_types = PLATFORM_CONTENT_TYPES.get(self.platform.lower(), [])
        if self.content_type not in valid_types:
            raise ValidationError(f"{self.platform} için geçerli içerik türleri: {', '.join(valid_types)}")

    class Meta:
        verbose_name = "Planning Post Platform Spesific"
        verbose_name_plural = "Planning Post Platform Spesifics"
        unique_together = ('planning_post', 'platform', 'content_type')  # A user cannot have multiple active bots on the same platform
        

    
class PlanningPostAssigner(BaseModel):
    user = models.ForeignKey(User, related_name='planning_post_assigners', on_delete=models.SET_NULL, null=True)
    planning_post = models.ForeignKey(PlanningPost, related_name='planning_post_assigners', on_delete=models.CASCADE)
    profession = models.ForeignKey(Profession, on_delete = models.SET_NULL, null = True, blank = True )
    time = models.PositiveIntegerField(verbose_name = _("Dəqiqə"), null = True, blank = True)    
        
    class Meta:
        verbose_name = "Planning Post Assigner"
        verbose_name_plural = "Planning Post Assigners"
        
    
    def __str__(self):
        return f"{self.user} - {self.planning_post}"
