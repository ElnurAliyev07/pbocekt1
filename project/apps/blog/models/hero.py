from django.db import models

from utils.models.singleton import SingletonModel
from utils.models.base_model import BaseModel


class HeroSection(SingletonModel, BaseModel):
    title = models.CharField(
        'Başlıq',
        max_length=200
    )
    description = models.TextField(
        'Qısa məlumat'
    )

    class Meta:
        verbose_name = 'Bloglar birinci bölüm'
        verbose_name_plural = 'Bloglar birinci bölüm'

    def __str__(self) -> str:
        return f'Bloglar səhifə birinci bölüm məlumatları'