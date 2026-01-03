from django.db import models

from utils.models.base_model import BaseModel
from utils.slugify.custom_slugify import custom_slugify

class FreelancerProfession(BaseModel):
    name = models.CharField(max_length = 512)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = ("Frilanser sahəsi")
        verbose_name_plural = ("Frilanser sahələri")