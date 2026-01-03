from utils.models.base_model import BaseModel

from django.db import models


class Profession(BaseModel):
    title = models.CharField(max_length = 255)
    is_active = models.BooleanField(default = False)

    def __str__(self):
        return self.title
    
    class Meta:
        ordering = ('pk',)