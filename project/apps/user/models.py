from enum import unique
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.translation import gettext_lazy as _

from django.core.exceptions import ValidationError
from django.templatetags.static import static

from urllib.parse import urlparse

from django.utils import timezone
from datetime import timedelta

import uuid

from utils.slugify.custom_slugify import custom_slugify
from utils.models.base_model import BaseModel
from apps.user.manager.custom_user_manager import CustomUserManager
    
from django.conf import settings

class CustomUser(AbstractUser, BaseModel):
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    email = models.EmailField(unique=True)
    slug = models.SlugField(
        "Link adı",
        help_text="Bu qismi boş buraxın. Avtomatik doldurulacaq.",
        null=True, blank=True        
    )
    is_banned = models.BooleanField(
        'Banned',
        default=False
    )
    is_verified = models.BooleanField(default=False)

    objects = CustomUserManager()

    username = None
     
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = 'İstifadəçi'
        verbose_name_plural = 'İstifadəçilər'
    
    @property
    def full_name(self):
        if self.get_full_name():
            return self.get_full_name()
        else:
            return f'Admin User'
        
    def __str__(self):
        return self.email

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = custom_slugify(f'{self.full_name}{uuid.uuid4().hex[:6]}')
        super(CustomUser, self).save(*args, **kwargs)



class OTP(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='otp')
    otp = models.CharField(max_length=6) 
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        self.expires_at = timezone.now() + timedelta(minutes=2)
        super().save(*args, **kwargs)

    def is_valid(self):
        return not self.is_used and timezone.now() < self.expires_at
    
    def __str__(self) -> str:
        return self.otp
    
    
class Language(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name
    

class Profession(models.Model):
    name = models.CharField(max_length=255, unique=True, verbose_name="Peşə")
    
    class Meta:
        verbose_name = "Peşə"
        verbose_name_plural = "Peşələr"

    def __str__(self):
        return self.name


class ProfileProfession(models.Model):
    profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name="profile_professions")
    profession = models.ForeignKey(Profession, on_delete=models.CASCADE, related_name="profession_profiles")
    is_main = models.BooleanField(default=False, verbose_name="Əsas peşə")

    class Meta:
        verbose_name = "Profil Peşəsi"
        verbose_name_plural = "Profil Peşələri"
        unique_together = ('profile', 'profession')  # Aynı profesyonu bir profile iki kez eklemeyi önler

    def __str__(self):
        main_status = " (Əsas)" if self.is_main else ""
        return f"{self.profile.user} - {self.profession.name}{main_status}"

    def clean(self):
        # Check if another is_main profession exists for this profile
        if self.is_main:
            existing_main = ProfileProfession.objects.filter(
                profile=self.profile, is_main=True
            ).exclude(pk=self.pk)  # Exclude the current instance
            if existing_main.exists():
                raise ValidationError("Bir profil üçün yalnız bir əsas peşə ola bilər.")

    def save(self, *args, **kwargs):
        # Call clean before saving
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        main_status = " (Əsas)" if self.is_main else ""
        return f"{self.profile.user} - {self.profession.name}{main_status}"


class UserLanguage(models.Model):
    # LEVEL_CHOICES = [
    #     ('A1', 'A1'),
    #     ('A2', 'A2'),
    #     ('B1', 'B1'),
    #     ('B2', 'B2'),
    #     ('C1', 'C1'),
    #     ('C2', 'C2'),
    # ]

    user_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name = 'user_languages')
    language = models.ForeignKey(Language, on_delete=models.CASCADE, related_name = 'user_languages')
    level = models.CharField(max_length=100)
    # level = models.CharField(max_length=2, choices=LEVEL_CHOICES)

    def __str__(self):
        return f"{self.user_profile.user.username} - {self.language.name} ({self.level})"
    
    
class Profile(BaseModel):
    GENDERS_CHOICES = [
        ('male', 'Kişi'),
        ('female', 'Qadın')
    ]
    image = models.ImageField(
        'Foto',
        null=True, blank=True,
        upload_to='users/'
    )
    background_image = models.ImageField(
        'Arka Plan Fotoğrafı',
        null=True, blank=True,
        upload_to='users/backgrounds/'
    )
    description = models.TextField(
        'Haqqında',
        null=True, blank=True
    )
    professions = models.ManyToManyField(
        Profession,
        through=ProfileProfession,
        related_name="profiles",
        verbose_name="Peşələr"
    )
    languages = models.ManyToManyField(Language, through=UserLanguage)
    location = models.CharField(
        max_length=800, 
        null=True, blank=True
    )
    rating = models.PositiveIntegerField(
            validators=[MinValueValidator(1), MaxValueValidator(5)],
            null=True, 
            blank = True
        )
    
    phone_number = models.CharField(
        'Əlaqə nömrəsi',
        max_length=20, 
        null=True, blank=True
    )
    facebook_link = models.URLField(
        'Facebook hesabı',
        null=True, blank=True
    )
    instagram_link = models.URLField(
        'Instagram hesabı',
        null=True, blank=True
    )
    tiktok_link = models.URLField(
        'Tiktok hesabı',
        null=True, blank=True
    )
    youtube_link = models.URLField(
        'Youtube hesabı',
        null=True, blank=True
    )
    user = models.OneToOneField(
        CustomUser, on_delete=models.CASCADE, 
        related_name="user_profile",
        verbose_name='İstifadəçi profili'
    )
    gender = models.CharField(max_length = 255, choices = GENDERS_CHOICES, null = True, blank = True)
    date_of_birth = models.DateField(null=True, blank = True)
    is_freelancer = models.BooleanField(default=False)

    
    class Meta:
        verbose_name = 'İstifadəçi profili'
        verbose_name_plural = 'İstifadəçi profilləri'

 

    def __str__(self) -> str:
        return f'{self.user}  profile'
    
    
    def get_image(self):
        if self.image:
            return f"{settings.MEDIA_SITE_URL}{settings.MEDIA_URL}{self.image.name}"
        default_picture_url = ''
        if self.gender == 'male':
            default_picture_url = f"{settings.MEDIA_SITE_URL}/static/images/profile/male.png"
        elif self.gender == 'female':
            default_picture_url = f"{settings.MEDIA_SITE_URL}/static/images/profile/female.png"
        else:
            default_picture_url = f"{settings.MEDIA_SITE_URL}/static/images/profile/default.png"
        return default_picture_url
    
    def get_background_image(self):
        if self.background_image:
            from django.conf import settings
            return f"{settings.MEDIA_SITE_URL}{settings.MEDIA_URL}{self.background_image.name}"
        return None
    
    @property
    def instagram_username(self):
        if self.instagram_link:
            parsed_url = urlparse(self.instagram_link)
            # Assuming the URL format is something like 'https://www.instagram.com/username/'
            path_segments = parsed_url.path.strip('/').split('/')
            if path_segments:
                return path_segments[0]
        return None
  
  
class ProfileSalaryType(models.Model):
    SALARY_CHOICES = [
        ('monthly', 'Aylıq'),
        ('project_based', 'Proyekt əsaslı'),
        ('package_based', 'Paket əsaslı'),
    ]
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="salaries")
    salary_type = models.CharField(max_length=50, choices=SALARY_CHOICES, verbose_name="Maaş növü")
    amount = models.PositiveBigIntegerField(verbose_name="Məbləğ")
    is_visible = models.BooleanField(default=True, verbose_name="Hamı üçün görünsün")

    class Meta:
        verbose_name = "Profil Maaşı"
        verbose_name_plural = "Profil Maaşları"

    def __str__(self):
        return f"{self.profile.user} - {self.get_salary_type_display()}: {self.amount}"


class Education(models.Model):
    institution = models.CharField(max_length=255, verbose_name="Müəssisə")
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="educations")
    started_year = models.IntegerField()
    finished_year = models.IntegerField()
    description = models.TextField(null=True, blank=True)
    
    def __str__(self):
        return self.institution
    
    
class Experience(models.Model):
    institution = models.CharField(max_length=255, verbose_name="Müəssisə")
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="experiences")
    started_year = models.IntegerField()
    finished_year = models.IntegerField()
    description = models.TextField(null=True, blank=True)
    
    def __str__(self):
        return self.institution
    
    
class Skill(models.Model):
    name = models.CharField(max_length=255, verbose_name="Skill")  
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="skills")
    
    def __str__(self):
        return self.name
    
    