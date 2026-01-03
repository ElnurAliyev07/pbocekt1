from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

from utils.models.base_model import BaseModel

from apps.workspace.models import Workspace

from utils.slugify.custom_slugify import custom_slugify

User = get_user_model()


class WorkScheduler(BaseModel):
    title = models.CharField(max_length=512)
    
    def __str__(self):
        return self.title
    
    class Meta:
        verbose_name = ("İş saatı")
        verbose_name_plural = ("İş saatları(Tam ştat | yarım ştat)")


class WorkMode(BaseModel):
    title = models.CharField(max_length=512)
    
    def __str__(self):
        return self.title

    class Meta:
        verbose_name = ("İş növü")
        verbose_name_plural = ("İş növləri(Ofis | Remote)")

class VacancyCategory(BaseModel):
    title = models.CharField(max_length=512)
    
    def __str__(self):
        return self.title
    
    class Meta:
        verbose_name = ("Vakansiya kateqoriyası")
        verbose_name_plural = ("Vakansiya kateqoriyaları")


class WorkspaceVacancy(BaseModel):
    title = models.CharField(max_length=512)
    slug=models.SlugField(
        null=True, blank=True,
        help_text="Bu qismi boş buraxın. Avtomatik doldurulacaq.",
        max_length=500    
    )
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name = 'workspace_vacancies', null = True, blank = True)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name = 'workspace_vacancies', null = True, blank = True)
    category = models.ForeignKey(VacancyCategory, on_delete=models.CASCADE, related_name = 'workspace_vacancies', null = True, blank = True)
    started = models.DateTimeField()
    ended = models.DateTimeField()
    establishment = models.TextField(null = True, blank = True)
    location = models.TextField(null = True, blank = True)
    experience_start = models.PositiveIntegerField(null = True, blank = True)
    experience_finish = models.PositiveIntegerField(null = True, blank = True)
    work_schedulers = models.ManyToManyField(WorkScheduler, related_name = 'workspace_vacancies', blank = True)
    work_modes = models.ManyToManyField(WorkMode, related_name = 'workspace_vacancies', blank = True)
    salary = models.CharField(max_length=512, null = True, blank = True)
    view_count = models.IntegerField(default = 0)
    
    def __str__(self):
        return self.title
    
    class Meta:
        verbose_name = ("Vakansiya")
        verbose_name_plural = ("Vakansiyalar")
    
    @property    
    def is_active(self):
        return self.started < timezone.now() < self.ended
    
    def save(self, *args, **kwargs):
        if not self.slug:
            # İlk slug'ı title'dan oluştur
            base_slug = custom_slugify(self.title)
            slug = base_slug
            counter = 1

            # Aynı slug varsa benzersiz bir slug oluştur
            while WorkspaceVacancy.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            self.slug = slug
        super(WorkspaceVacancy, self).save(*args, **kwargs)
        
        
class VacancyDesription(BaseModel):
    description = models.TextField()
    vacancy = models.ForeignKey(WorkspaceVacancy, on_delete=models.CASCADE, related_name = 'vacancy_descriptions')
    
    def __str__(self):
        return self.description
    
    class Meta:
        verbose_name = ("Vakansiya məlumatı")
        verbose_name_plural = ("Vakansiya məlumatları")
    
    
class VacancyRequirement(BaseModel):
    requirement = models.TextField()
    vacancy = models.ForeignKey(WorkspaceVacancy, on_delete=models.CASCADE, related_name = 'vacancy_requirements')
    
    def __str__(self):
        return self.requirement
    
    class Meta:
        verbose_name = ("Vakansiya tələbi")
        verbose_name_plural = ("Vakansiya tələbləri")