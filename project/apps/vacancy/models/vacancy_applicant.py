from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

from utils.models.base_model import BaseModel
from ..models import WorkspaceVacancy

User = get_user_model()


class VacancyApplicant(BaseModel):
    STATUS_CHOICES = (
        ('pending', _('Gözləmədədir')),  # Müraciət qəbul edilib və baxılmağı gözləyir.
        ('under_review', _('Baxılır')),  # Müraciət qiymətləndirilir.
        ('interview', _('Müsahibə mərhələsindədir')),  # Müsahibə mərhələsinə keçib.
        ('offer_sent', _('Təklif göndərilib')),  # İş təklifi göndərilib.
        ('accepted', _('Qəbul edilib')),  # Təklif qəbul olunub.
        ('rejected', _('Rədd edilib')),  # Müraciət rədd olunub.
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='vacancy_applications')
    vacancy = models.ForeignKey(WorkspaceVacancy, on_delete=models.CASCADE, related_name='vacancy_applications')
    first_name = models.CharField(max_length=255, null=True, blank=True)
    last_name = models.CharField(max_length=255, null=True, blank=True)
    message = models.TextField(null=True, blank=True)  # İstifadəçinin əlavə mesajı
    resume = models.FileField(upload_to='resumes/', null=True, blank=True)  # CV yükləmə sahəsi
    link = models.URLField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    def save(self, *args, **kwargs):
        if self.pk:
            previous = VacancyApplicant.objects.get(pk=self.pk)
            if previous.status != self.status:
                VacancyApplicantStatusHistory.objects.create(
                    applicant=self,
                    previous_status=previous.status,
                    new_status=self.status,
                    changed_by=kwargs.pop('changed_by', None)
                )
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username} - {self.vacancy.title}"

    class Meta:
        verbose_name = _("Vakansiya müraciəti")
        verbose_name_plural = _("Vakansiya müraciətləri")


class VacancyApplicantStatusHistory(models.Model):
    applicant = models.ForeignKey(
        VacancyApplicant,
        on_delete=models.CASCADE,
        related_name='status_history',
        verbose_name=_('Müraciət')
    )
    previous_status = models.CharField(
        max_length=20,
        choices=VacancyApplicant.STATUS_CHOICES,
        verbose_name=_('Əvvəlki Status')
    )
    new_status = models.CharField(
        max_length=20,
        choices=VacancyApplicant.STATUS_CHOICES,
        verbose_name=_('Yeni Status')
    )
    changed_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Dəyişiklik Tarixi'))
    changed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('Dəyişikliyi Edən')
    )

    def __str__(self):
        return f"{self.applicant} - {self.previous_status} → {self.new_status}"

    class Meta:
        verbose_name = _("Müraciət Status Tarixi")
        verbose_name_plural = _("Müraciət Status Tarixləri")
        ordering = ('-changed_at',)
