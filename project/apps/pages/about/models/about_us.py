from django.db import models

from utils.models.singleton import SingletonModel
from utils.models.base_model import BaseModel




class AboutUs(SingletonModel, BaseModel):
    hero_image_overlay = models.ImageField(upload_to = 'about/')
    description = models.TextField(
        'Haqqımızda məlumat'
    )
    
    class Meta:
        verbose_name = 'Haqqımızda'
        verbose_name_plural = 'Haqqımızda'

    def __str__(self) -> str:
        return f'Haqqımızda məlumat'
    
    
class Statistics(BaseModel):
    about_us = models.OneToOneField(AboutUs, blank=True, null=True, on_delete=models.SET_NULL, related_name = 'statistic')
    
    freelancer = models.IntegerField(
        'Frilanser sayı',
        blank=True,
        null=True,
        default = 0 
    )
    projects = models.IntegerField(
        'Proyekt sayı',
        blank=True,
        null=True,
        default = 0 
        
    )
    company = models.IntegerField(
        'Sifariş sayı',
        blank=True,
        null=True,
        default = 0 
    )
    order = models.IntegerField(
        'Sifariş sayı',
        blank=True,
        null=True,
        default = 0 
    )
    number_of_hires = models.IntegerField(
        'İşə götürülmə sayı',
        blank=True,
        null=True,
        default = 0
    )
    
    
    class Meta:
        verbose_name = 'Statistika'
        verbose_name_plural = 'Statistika'

    def __str__(self) -> str:
        return f'Statistika'
    

class Punkt(BaseModel):
    title = models.CharField(
        'Başlıq',
        max_length=500
    )
    about = models.ForeignKey(
        AboutUs,
        verbose_name='Haqqımızda',
        on_delete=models.CASCADE,
        related_name='punkts'
    )
    
    
    class Meta:
        verbose_name = 'Punkt'
        verbose_name_plural = 'Punktlar'
    
    def __str__(self) -> str:
        return f'Punkt məlumatları'