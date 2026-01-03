from django.db import models
from django.contrib.auth import get_user_model
from django.urls import reverse_lazy
from django.contrib.contenttypes.fields import GenericRelation
from django.utils.translation import gettext_lazy as _

from utils.models.base_model import BaseModel
from utils.slugify.custom_slugify import custom_slugify
from utils.text.truncate_content import truncate
from utils.upload.task_image_upload import upload_to
from utils.mixins.slug import SlugMixin

from apps.documents.models import File

from .project import WorkspaceProject
from apps.social_medias.models.platform import SocialMediaPlatform



User = get_user_model()


class Task(BaseModel,SlugMixin):
    slug_source_field = 'title'
    STATUS_CHOICES = [
        ('pending', _('Gözləmədə')),
        ('must_be_done', _('Edilməlidir')),
        ('must_be_done_again', _('Yenidən edilməlidir')),
        ('in_progress', _('Davam edir')),
        ('completed', _('Tamamlandı')),
        ('accepted', _('Qəbul edildi')),
        ('rejected', _('Rədd edildi')),
        ('cancelled', _('Ləğv edildi'))
    ]
    TASK_CATEGORIES = [
        ('social_media', _('Sosial Media')),
        ('content', _('Məzmun')),
        ('design', _('Dizayn')),
        ('development', _('İnkişaf')),
        ('marketing', _('Marketinq')),
        ('other', _('Digər'))
    ]
    TASK_SUBCATEGORIES = [
        # Sosial Media Alt Kategoriyaları
        ('social_media_post', _('Sosial Media Paylaşımı')),
        ('social_media_campaign', _('Sosial Media Kampaniyası')),
        ('social_media_analysis', _('Sosial Media Analizi')),
        
        # Məzmun Alt Kategoriyaları
        ('content_article', _('Məqalə')),
        ('content_blog', _('Blog Yazısı')),
        ('content_news', _('Xəbər')),
        ('content_script', _('Ssenari')),
        
        # Dizayn Alt Kategoriyaları
        ('design_graphic', _('Qrafik Dizayn')),
        ('design_ui', _('UI Dizayn')),
        ('design_ux', _('UX Dizayn')),
        ('design_illustration', _('İllüstrasiya')),
        
        # İnkişaf Alt Kategoriyaları
        ('development_frontend', _('Frontend İnkişafı')),
        ('development_backend', _('Backend İnkişafı')),
        ('development_mobile', _('Mobil İnkişaf')),
        ('development_testing', _('Test')),
        
        # Marketinq Alt Kategoriyaları
        ('marketing_seo', _('SEO')),
        ('marketing_email', _('E-poçt Marketinqi')),
        ('marketing_ppc', _('PPC')),
        ('marketing_analytics', _('Marketinq Analizi')),
        
        # Digər
        ('other_general', _('Ümumi'))
    ]
    
    PRIORITY_CHOICES = [
        ('highest', 'Highest'),
        ('medium', 'Medium'),
        ('low', 'Low'),
        ('lowest', 'Lowest')
    ]

    title = models.CharField(
        'Başlıq',
        max_length=200,
    )
    task_category = models.CharField(
        max_length=100,
        choices=TASK_CATEGORIES,
        null=True,
        blank=True,
        verbose_name='Görev Kategorisi'
    )

    task_subcategory = models.CharField(
        max_length=100,
        choices=TASK_SUBCATEGORIES,
        null=True,
        blank=True,
        verbose_name='Görev Alt Kategorisi'
    )

    content = models.TextField(
        verbose_name='Tapşırığın mətni',
        null=True, blank=True
    )
    task_files = models.ManyToManyField(
        File,
        related_name='task_files',
        verbose_name='Task faylları',
        blank=True
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='Status'
    )

    priority = models.CharField(
        'Vaciblik dərəcəsi',
        max_length=30,
        choices=PRIORITY_CHOICES,
        default=PRIORITY_CHOICES[0][0],
        null=True, blank=True
    )
    
    task_creator = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='project_tasks',
        verbose_name='Taskı əlavə etdi'
    )

    task_checker = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name='checked_tasks',
        verbose_name='Taskı yoxlayacaq',
        blank=True,
        null=True
    )
    
    task_assigner = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name='assigned_tasks',
        verbose_name='Taskı icra edəcək',
        blank=True,
        null=True
    )


    planning_post = models.OneToOneField(
        'workspace.PlanningPost',
        on_delete=models.SET_NULL,
        related_name='project_task',
        verbose_name='Planning Post',
        null = True,
        blank = True
    )
    
    completed = models.BooleanField(default=False)
    project = models.ForeignKey(
        WorkspaceProject,
        on_delete=models.CASCADE,
        related_name='project_tasks',
        verbose_name='Layihə'
    )
    started = models.DateTimeField(
        'Tapşırığın başlama vaxtı',
        null=True, blank=True
    )
    deadline = models.DateTimeField(
        'Taskın bitmə tarixi',
        null=True, blank=True
    )
   
    slug = models.SlugField(
        "Link adı",
        help_text="Bu qismi boş buraxın. Avtomatik doldurulacaq.",
        null=True, blank=True        
    )
    content_history = models.JSONField(
        default=list,
        null=True, blank=True
    )
    client_accepted = models.BooleanField(
        default=False
    )
    feedback_text = models.TextField(verbose_name='Feedback Metni', null=True, blank=True)

    feedback_files = models.ManyToManyField(
        File,
        blank=True,
        related_name='feedback_tasks',
        verbose_name='Feedback Dosyaları'
    )
    
    rejected_reason = models.TextField(
        'Rədd edilmə səbəbi',
        null=True, blank=True
    )
    is_social_media_task = models.BooleanField(
        default=False,
        verbose_name='Sosial media taskıdır?'
    )
    
    

    class Meta:
        verbose_name = 'Tapşırıq'
        verbose_name_plural = 'Tapşırıqlar'
        # unique_together = ['project', 'title']
        indexes = [models.Index(
            fields=['created', 'priority'],
        )]
        ordering = ('-created', 'priority')

    @property
    def truncated_content(self):
        return truncate(self.content)
    
    @property
    def started_date(self):
        return self.started.strftime('%m/%d/%Y, %H:%M')
    
    @property
    def deadline_date(self):
        return self.deadline.strftime('%d/%m/%Y, %H:%M')
    
    @property
    def completed_percent(self):
        if self.completed and self.subtasks.count() == 0:
            return 100
        elif self.completed == False and self.subtasks.count() == 0:
            return 0
        elif self.completed == False and self.subtasks.count() > 0:
            percent = 0
            count = self.subtasks.count()
            desired_percent = 100/count
            for task in self.subtasks.all():
                if task.completed:
                    percent += desired_percent
            return percent
        else:
            return 100
        

    def save(self, *args, **kwargs):
        if self.pk:
            previous = Task.objects.get(pk=self.pk)
            if previous.status != self.status:
                TaskStatusHistory.objects.create(
                    task=self,
                    previous_status=previous.status,
                    new_status=self.status,
                    changed_by=kwargs.pop('changed_by', None)
                )
        # if self.pk:
        #     self.content_history.append(self.ready_content)
        super(Task, self).save(*args, **kwargs)

    def __str__(self) -> str:
        return f'{self.project} / {self.title}' 
    
    def get_absolute_url(self):
        return reverse_lazy("task-detail", args=[self.id])
    

class TaskStatusHistory(models.Model):
    task = models.ForeignKey(
        'Task',
        on_delete=models.CASCADE,
        related_name='status_history',
        verbose_name='Task'
    )
    previous_status = models.CharField(
        max_length=20,
        choices=Task.STATUS_CHOICES,
        verbose_name='Əvvəlki Status'
    )
    new_status = models.CharField(
        max_length=20,
        choices=Task.STATUS_CHOICES,
        verbose_name='Yeni Status'
    )
    changed_at = models.DateTimeField(auto_now_add=True, verbose_name='Dəyişiklik Tarixi')
    changed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Dəyişikliyi Edən'
    )

    class Meta:
        verbose_name = 'Task Status Tarixi'
        verbose_name_plural = 'Task Status Tarixləri'
        ordering = ('pk',)

    def __str__(self):
        return f"{self.task} - {self.previous_status} → {self.new_status}"
    

class Platform(BaseModel):
    title = models.CharField(max_length = 255, choices=SocialMediaPlatform.choices)
    link = models.URLField(null = True, blank = True)
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name='platforms',
        verbose_name='Platforma',
        null = True,
        blank = True 
    )