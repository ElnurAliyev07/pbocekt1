from django.db import models
from django.contrib.auth import get_user_model
from utils.models.base_model import BaseModel

User = get_user_model()

from ..models import Package

class Portfolio(BaseModel):
    name = models.CharField(max_length = 512, null = True, blank = True)
    link = models.URLField(null = True, blank = True)
    cover_image = models.ImageField(upload_to = 'package-portfolio/')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, related_name = 'package_portfolios', null = True, blank = True)
    package = models.ForeignKey(Package, on_delete=models.SET_NULL, related_name = 'package_portfolios', null = True, blank = True)
    
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = ("Portfolyo")
        verbose_name_plural = ("Portfolyolar")