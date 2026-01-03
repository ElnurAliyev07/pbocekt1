from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class PackageInterest(models.Model):
    """Model to store user interest in AI-suggested packages"""
    
    STATUS_CHOICES = [
        ('new', 'Yeni'),
        ('contacted', 'Əlaqə saxlanılıb'),
        ('completed', 'Tamamlanıb'),
    ]
    
    package_name = models.CharField(
        'Paket adı',
        max_length=255
    )
    name = models.CharField(
        'İstifadəçi adı',
        max_length=100
    )
    email = models.EmailField(
        'Email'
    )
    phone = models.CharField(
        'Telefon',
        max_length=20
    )
    message = models.TextField(
        'Mesaj',
        null=True,
        blank=True
    )
    status = models.CharField(
        'Status',
        max_length=20,
        choices=STATUS_CHOICES,
        default='new'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='package_interests',
        verbose_name='İstifadəçi'
    )
    created_at = models.DateTimeField(
        'Yaradılma tarixi',
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        'Yenilənmə tarixi',
        auto_now=True
    )
    
    class Meta:
        verbose_name = 'Paket Marağı'
        verbose_name_plural = 'Paket Maraqları'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['status']),
            models.Index(fields=['email']),
        ]
    
    def __str__(self):
        return f"{self.name} - {self.package_name} ({self.status})"
