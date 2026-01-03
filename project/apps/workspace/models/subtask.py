from django.db import models
from django.contrib.auth import get_user_model

from django.utils.translation import gettext_lazy as _

from utils.models.base_model import BaseModel
from utils.slugify.custom_slugify import custom_slugify
from utils.text.truncate_content import truncate
from utils.upload.task_image_upload import upload_to
from utils.constants.subtask import SUBTASK_TYPES
from .task import Task

from apps.documents.models import File




User = get_user_model()

class Subtask(BaseModel):
    STATUS_CHOICES = [
        ('pending', _('Gözləmədə')),
        ('must_be_done', _('Edilməlidir')),
        ('must_be_done_again', _('Yenidən edilməlidir')),
        ('in_progress', _('Davam edir')),
        ('completed', _('Tamamlandı')),
        ('accepted', _('Qəbul edildi')),
        ('rejected', _('Rədd edildi'))
    ]
   
    job = models.TextField(
        'Görülməli olan iş',
        null = True,
        blank = True
    )
    subtask_files = models.ManyToManyField(
        File,
        related_name='subtask_files',
        verbose_name='Subtask faylları',
        blank=True
    )
    subtask_creator = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='subtasks',
        verbose_name='Subtaskı əlavə etdi'
    )
    
    subtask_checker = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name='checked_subtasks',
        verbose_name='Subtaskı yoxlayacaq',
        blank=True,
        null=True
    )
    next_subtask = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        related_name='previous_subtasks',
        verbose_name='Sonraki Subtask',
        null=True,
        blank=True
    )
    
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name='subtasks',
        verbose_name='Tapşırq'
    )
    assigned_to = models.ForeignKey(
        'workspace.TaskAssignedMember',
        on_delete=models.CASCADE,
        related_name='subtask',
        null=True, blank=True
    )
    started_date = models.DateTimeField(
        'Subtaskın başlama vaxtı'
    )
    deadline = models.DateTimeField(
        'Subtaskın bitmə tarixi'
    )
    content = models.TextField(
        verbose_name='Hazır Mətn',
        null=True, blank=True
    )
    
    subtask_status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='Status'
    )
    completed = models.BooleanField(default=False)
    slug = models.SlugField(
        "Link adı",
        help_text="Bu qismi boş buraxın. Avtomatik doldurulacaq.",
        null=True,
        blank=True
    )
    feedback_text = models.TextField(verbose_name='Feedback Metni', null=True, blank=True)

    feedback_files = models.ManyToManyField(
        File,
        blank=True,
        related_name='feedback_subtasks',
        verbose_name='Feedback Dosyaları'
    )
    
    rejected_reason = models.TextField(
        'Rədd edilmə səbəbi',
        null=True, blank=True
    )
    
    class Meta:
        verbose_name = 'Subtasks'
        verbose_name_plural = 'Subtasks'
        indexes = [models.Index(
            fields = ['created']
        )]
        ordering = ('-created',)

    @property
    def truncated_content(self):
        return truncate(self.content)

    def save(self, *args, **kwargs):
        if self.pk:
            previous = Subtask.objects.get(pk=self.pk)
            if previous.subtask_status != self.subtask_status:
                SubtaskStatusHistory.objects.create(
                    subtask=self,
                    previous_status=previous.subtask_status,
                    new_status=self.subtask_status,
                    changed_by=kwargs.pop('changed_by', None)
                )

        if not self.slug:
            self.slug = custom_slugify(self.job)

        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f'{self.task} {self.job}' 


class SubtaskType(models.Model):
    subtask = models.ForeignKey(
        'Subtask',
        on_delete=models.CASCADE,
        related_name='subtask_types',
        verbose_name='Subtask'
    )
    type = models.CharField(
        max_length=100,
        choices=SUBTASK_TYPES,
        null=True,
        blank=True,
        verbose_name='Görev Kategorisi'
    )
    
    class Meta:
        verbose_name = 'Subtask Type'
        verbose_name_plural = 'Subtask Types'
        unique_together = ('subtask', 'type')
    
class SubtaskStatusHistory(models.Model):
    subtask = models.ForeignKey(
        'Subtask',
        on_delete=models.CASCADE,
        related_name='status_history',
        verbose_name='Subtask'
    )
    previous_status = models.CharField(
        max_length=20,
        choices=Subtask.STATUS_CHOICES,
        verbose_name='Əvvəlki Status'
    )
    new_status = models.CharField(
        max_length=20,
        choices=Subtask.STATUS_CHOICES,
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
        verbose_name = 'Subtask Status Tarixi'
        verbose_name_plural = 'Subtask Status Tarixləri'
        ordering = ('pk',)

    def __str__(self):
        return f"{self.subtask} - {self.previous_status} → {self.new_status}"