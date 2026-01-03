from django.db import models

from utils.models.base_model import BaseModel


class Wallet(BaseModel):
    description = models.CharField(max_length=500)
    amount = models.FloatField()
    date = models.DateTimeField()
    
    def __str__(self):
        return f'{self.description} - {self.amount} - {self.date}'