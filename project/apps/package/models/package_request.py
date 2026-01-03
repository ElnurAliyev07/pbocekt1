from django.db import models
from django.contrib.auth import get_user_model
from apps.package.models.package import Package

User = get_user_model()


class PackageRequest(models.Model):
    """
    İstifadəçinin AI paketinə müraciəti
    Bu paket sonra admin tərəfindən təsdiqlənib real paketə çevrilir
    """
    STATUS_CHOICES = [
        ('pending', 'Gözləmədə'),
        ('approved', 'Təsdiqlənib'),
        ('rejected', 'Rədd edilib'),
    ]
    
    # AI-dən gələn məlumatlar
    package_name = models.CharField('Paket adı', max_length=255)
    description = models.TextField('Təsvir')
    price = models.DecimalField('Qiymət', max_digits=10, decimal_places=2)
    period = models.IntegerField('Müddət (gün)')
    
    # İstifadəçi məlumatları
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='package_requests',
        verbose_name='İstifadəçi',
        null=True,
        blank=True
    )
    contact_name = models.CharField('Ad', max_length=100)
    contact_email = models.EmailField('Email')
    contact_phone = models.CharField('Telefon', max_length=20)
    additional_notes = models.TextField('Əlavə qeydlər', blank=True, null=True)
    
    # Status
    status = models.CharField(
        'Status',
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    
    # Əgər təsdiqlənibsə, hansı paketə çevrilib
    approved_package = models.ForeignKey(
        Package,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='requests',
        verbose_name='Təsdiqlənmiş paket'
    )
    
    # Tarixlər
    created_at = models.DateTimeField('Yaradılma tarixi', auto_now_add=True)
    updated_at = models.DateTimeField('Yenilənmə tarixi', auto_now=True)
    
    class Meta:
        verbose_name = 'Paket Müraciəti'
        verbose_name_plural = 'Paket Müraciətləri'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return f"{self.package_name} - {self.contact_name} ({self.get_status_display()})"


class PackageFreelancerInvitation(models.Model):
    """
    Paketə freelancer dəvəti
    """
    STATUS_CHOICES = [
        ('pending', 'Gözləmədə'),
        ('accepted', 'Qəbul edilib'),
        ('declined', 'Rədd edilib'),
    ]
    
    package = models.ForeignKey(
        Package,
        on_delete=models.CASCADE,
        related_name='freelancer_invitations',
        verbose_name='Paket'
    )
    freelancer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='package_invitations',
        verbose_name='Freelancer'
    )
    invited_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='sent_invitations',
        verbose_name='Dəvət edən'
    )
    
    status = models.CharField(
        'Status',
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    
    message = models.TextField(
        'Dəvət mesajı',
        blank=True,
        null=True
    )
    
    response_message = models.TextField(
        'Cavab mesajı',
        blank=True,
        null=True,
        help_text='Freelancer-in cavabı'
    )
    
    # Tarixlər
    created_at = models.DateTimeField('Dəvət tarixi', auto_now_add=True)
    responded_at = models.DateTimeField('Cavab tarixi', null=True, blank=True)
    
    class Meta:
        verbose_name = 'Freelancer Dəvəti'
        verbose_name_plural = 'Freelancer Dəvətləri'
        ordering = ['-created_at']
        unique_together = ['package', 'freelancer']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['status']),
            models.Index(fields=['freelancer', 'status']),
        ]
    
    def __str__(self):
        return f"{self.package.name} → {self.freelancer.get_full_name()} ({self.get_status_display()})"
