from django.db import models

from utils.models.base_model import BaseModel


class Info(BaseModel):
    title = models.CharField(max_length = 512)
    description = models.TextField(null = True, blank = True)
    location = models.TextField(null = True, blank = True)
    location_iframe_link = models.TextField(null = True, blank = True)
    
    class Meta:
        verbose_name = 'Əlaqə məlumatları'
        verbose_name_plural = 'Əlaqə məlumatları'

    def __str__(self) -> str:
        return "Əlaqə məlumatları"
    
    
class Email(BaseModel):
    info = models.ForeignKey(Info, related_name='emails', on_delete=models.SET_NULL, null=True, blank = True)
    email = models.EmailField(unique=True)

    class Meta:
        verbose_name = 'Email'
        verbose_name_plural = 'Email'

    def __str__(self) -> str:
        return self.email
    

class Phone(BaseModel):
    info = models.ForeignKey(Info, related_name='phones', on_delete=models.SET_NULL, null=True, blank = True)
    phone = models.CharField(max_length=20, unique=True)

    class Meta:
        verbose_name = 'Telefon'
        verbose_name_plural = 'Telefon'

    def __str__(self) -> str:
        return self.phone