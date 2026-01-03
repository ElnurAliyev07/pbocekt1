from django.db import models
from django.core.exceptions import ValidationError

from apps.freelancer.models.freelancer_profession import FreelancerProfession

from ckeditor.fields import RichTextField

from utils.models.base_model import BaseModel
from utils.slugify.custom_slugify import custom_slugify


        

class PackageCategory(BaseModel):
    name = models.CharField(max_length = 512)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = ("Paket kateqoriyası")
        verbose_name_plural = ("Paket kateqoriyaları")
        

class Package(BaseModel):
    STATUS_CHOICES = [
        ('draft', 'Qaralama'),
        ('pending_freelancers', 'Freelancer gözləyir'),
        ('ready_for_sale', 'Satışa hazır'),
        ('active', 'Aktiv'),
        ('inactive', 'Deaktiv'),
    ]
    
    name = models.CharField(max_length = 512)
    slug = models.SlugField(null = True, blank = True)
    cover_image = models.FileField(upload_to = 'packages/', null=True, blank=True)
    category = models.ForeignKey(PackageCategory, on_delete=models.SET_NULL, related_name = 'packages', null = True, blank = True)
    description = RichTextField(null = True, blank = True)
    price = models.FloatField(null=True, blank=True)
    price_min = models.FloatField(null=True, blank=True)
    price_max = models.FloatField(null=True, blank=True)
    period = models.IntegerField(null=True, blank = True)
    status = models.CharField(
        'Status',
        max_length=30,
        choices=STATUS_CHOICES,
        default='draft'
    )
    
    def clean(self):
        super().clean()  # Əgər başqa doğrulama funksiyaları varsa, onların da işləməsini təmin edir.

        # price və price_min/price_max əlaqəsinin yoxlanışı
        if self.price and (self.price_min or self.price_max):
            raise ValidationError(
                "Əgər 'price' dəyəri təyin olunubsa, 'price_min' və 'price_max' sahələri boş olmalıdır."
            )
        if not self.price and (self.price_min is None or self.price_max is None):
            raise ValidationError(
                "Əgər 'price' dəyəri təyin olunmayıbsa, həm 'price_min', həm də 'price_max' dəyərləri doldurulmalıdır."
            )
        if self.price_min and self.price_max and self.price_min > self.price_max:
            raise ValidationError(
                "'price_min' dəyəri 'price_max' dəyərindən böyük ola bilməz."
            )
    
    def save(self, *args, **kwargs):
        super().clean()
        if not self.slug:
            # İlk slug'ı title'dan oluştur
            base_slug = custom_slugify(self.name)
            slug = base_slug
            counter = 1

            # Aynı slug varsa benzersiz bir slug oluştur
            while Package.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            self.slug = slug
        super(Package, self).save(*args, **kwargs)
        
    def __str__(self):
        return self.name
    
    
    @property
    def rating(self):
        return 4
    
    @property
    def price_range(self):
        return f"{self.price_min} - {self.price_max}"
    
    @property
    def freelancer_count(self):
        return 4
    
    class Meta:
        verbose_name = ("Paket")
        verbose_name_plural = ("Paketlər")
        

class PackageFreelancerProfession(BaseModel):
    package = models.ForeignKey(Package, on_delete=models.CASCADE, related_name = 'package_freelancer_professions')
    freelancer_profession = models.ForeignKey(FreelancerProfession, on_delete=models.CASCADE, related_name = 'package_freelancer_professions')
    price = models.FloatField(null=True, blank=True)

    class Meta:
        verbose_name = ("Paket frilanser sahəsi")
        verbose_name_plural = ("Paket frilanser sahələri")
    
    def __str__(self):
        return f"{self.package.name} - {self.freelancer_profession.name}"
        
        
class PackageRequirement(BaseModel):
    requirement = models.TextField()
    package = models.ForeignKey(Package, on_delete=models.CASCADE, related_name = 'package_requirements')
    def __str__(self):
        return self.requirement
    
    
    class Meta:
        verbose_name = ("Paket şərti")
        verbose_name_plural = ("Paket şərtləri")