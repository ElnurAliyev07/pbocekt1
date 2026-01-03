from django.db import models
from django.conf import settings

from django.contrib.auth import get_user_model

User = get_user_model()


class Portfolio(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='portfolios',
        verbose_name="İstifadəçi"
    )
    title = models.CharField(max_length=255, blank=True, null=True, verbose_name="Başlıq")
    description = models.TextField(blank=True, null=True, verbose_name="Təsvir")
    link = models.URLField(max_length=500, blank=True, null=True, verbose_name="Link")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yaradılma tarixi")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Yenilənmə tarixi")

    class Meta:
        verbose_name = "Portfolio"
        verbose_name_plural = "Portfoliolar"

    def __str__(self):
        return self.title

class PortfolioMedia(models.Model):
    portfolio = models.ForeignKey(
        Portfolio,
        on_delete=models.CASCADE,
        related_name='medias',
        verbose_name="Portfolio"
    )
    image = models.ImageField(upload_to='portfolio/media/', verbose_name="Şəkil")
    is_main = models.BooleanField(default=False, verbose_name="Əsas şəkil")
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name="Yüklənmə tarixi")

    class Meta:
        verbose_name = "Portfolio Media"
        verbose_name_plural = "Portfolio Medialar"

    def save(self, *args, **kwargs):
        if self.is_main:
            # Set all other media for this portfolio to is_main=False
            PortfolioMedia.objects.filter(
                portfolio=self.portfolio,
                is_main=True
            ).exclude(pk=self.pk).update(is_main=False)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.portfolio.title} üçün media ({'Əsas' if self.is_main else 'İkincil'})"
