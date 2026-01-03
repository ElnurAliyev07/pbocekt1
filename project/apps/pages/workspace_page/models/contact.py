from django.db import models

from utils.models.base_model import BaseModel


class ContactSection(BaseModel):
    title = models.CharField(max_length=800)
    description = models.TextField(null = True, blank = True)
    image_overlay = models.ImageField(upload_to='home-contact/', null=True, blank=True)
    
    class Meta:
        verbose_name = 'Kontakt'
        verbose_name_plural = 'Kontakt'
        
    def __str__(self):
        return "Kontakt"