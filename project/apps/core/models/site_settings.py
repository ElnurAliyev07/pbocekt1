from django.db import models
from utils.models.base_model import BaseModel
from utils.models.singleton import SingletonModel

class SiteSettings(BaseModel, SingletonModel):
    site_name = models.CharField(max_length=255, verbose_name="Site Name")
    logo = models.ImageField(upload_to='logos/', verbose_name="Site Logo", null=True, blank=True)
    favicon = models.ImageField(upload_to='favicons/', verbose_name="Favicon", null=True, blank=True)
    
    facebook = models.URLField(
        'Facebook hesab linki',
        null=True, blank=True
    )
    youtube = models.URLField(
        'Youtube hesab linki',
        null=True, blank=True
    )
    instagram = models.URLField(
        'Instagram hesab linki',
        null=True, blank=True
    )
    linkedin = models.URLField(
        'Linkedin hesab linki',
        null=True, blank=True
    )
    tiktok = models.URLField(
        'Tiktok hesab linki',
        null=True, blank=True
    )
   
    class Meta:
        verbose_name = "Site Setting"
        verbose_name_plural = "Site Settings"

    def __str__(self):
        return self.site_name
