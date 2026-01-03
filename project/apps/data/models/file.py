from django.db import models

from utils.models.base_model import BaseModel


class File(BaseModel):
    file = models.FileField(upload_to='data/files')
    
    
    def __str__(self):
        return 'File'