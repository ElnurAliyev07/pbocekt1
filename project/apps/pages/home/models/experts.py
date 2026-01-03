from django.db import models

from utils.models.base_model import BaseModel


class ExpertsSection(BaseModel):
    image = models.FileField(upload_to='experts/', null=True, blank=True, verbose_name='Şəkil')
    title = models.CharField(max_length=800, verbose_name='Başlıq', null = True, blank = True)
    description = models.TextField(null = True, blank = True, verbose_name='Təsvir')
    
    
    class Meta:
        verbose_name = 'Expert'
        verbose_name_plural = 'Ekspertlər'
        
    def __str__(self):
        return "Expert"


class Punkt(BaseModel):
    experts_section = models.ForeignKey(ExpertsSection, on_delete=models.CASCADE, related_name='punkts', verbose_name='Section')
    title = models.CharField(max_length=800, verbose_name='Başlıq', null = True, blank = True)
    description = models.TextField(null = True, blank = True, verbose_name='Təsvir')
    count = models.CharField(max_length=10, verbose_name='Count', null = True, blank = True)
    
    class Meta:
        verbose_name = 'Punkt'
        verbose_name_plural = 'Punktlar'
        