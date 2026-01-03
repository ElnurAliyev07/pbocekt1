from django.db import models

from utils.models.base_model import BaseModel


class DataProfession(BaseModel):
    title = models.CharField(max_length = 255)
    is_active = models.BooleanField(default = False)

    def __str__(self):
        return self.title
    
    class Meta:
        ordering = ('pk',)
        
class DataLanguage(BaseModel):
    title = models.CharField(max_length = 255)
    is_active = models.BooleanField(default = False)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ('pk',)

class DataCategory(BaseModel):
    title = models.CharField(max_length = 255)


    def __str__(self):
        return self.title

    class Meta:
        ordering = ('pk',)


class DataUser(BaseModel):
    full_name = models.CharField(max_length = 255)
    email = models.EmailField()
    phone = models.CharField(max_length = 255)
    categories = models.ManyToManyField(DataCategory, related_name = 'users', blank = True)
    professions = models.ManyToManyField(DataProfession, related_name = 'users', blank = True)
    education = models.TextField(null = True, blank = True)
    experience = models.TextField(null = True, blank = True)
    price = models.CharField(max_length = 255, null = True, blank = True)
    languages = models.ManyToManyField(DataLanguage, related_name = 'users', blank = True)
    portfolio = models.URLField(null = True, blank = True)
    file = models.FileField(upload_to = 'data-user/protfolio' ,null = True, blank = True)
    message = models.TextField(null = True, blank = True)

    def __str__(self):
        return self.full_name

