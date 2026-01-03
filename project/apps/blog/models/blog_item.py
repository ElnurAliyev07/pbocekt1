from django.db import models
from django.contrib.auth import get_user_model
from django.utils.text import slugify

from ckeditor_uploader.fields import RichTextUploadingField

from utils.models.base_model import BaseModel
from utils.manager.published_blog import PublishedBlogManager
from utils.slugify.custom_slugify import custom_slugify


from .blog_category import BlogCategory
from .blog_ip import IP
from .blog_tag import BlogTag

User = get_user_model()


class Blog(BaseModel):
        
    class Status(models.TextChoices):
        DRAFT = 'DF', 'Draft'
        PUBLISHED = 'PB', 'Published'

    blog_title = models.CharField(
        'Məqalə başlığı', 
        max_length=100
    )
    blog_content = RichTextUploadingField(
        'Məqalə mətni'
    )
    blog_image = models.ImageField(
        'Cover foto', 
        upload_to='blogs/'
    )
    liked_count = models.IntegerField(
        'Bəyənmə sayı',
        default=0
    )
    category = models.ForeignKey(
        BlogCategory, 
        related_name='blogs', 
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
        verbose_name='Kateqoriya'
    )
    tag = models.ManyToManyField(
        BlogTag,
        related_name='blogs',
        verbose_name='Teq',
        blank=True
    )
    slug=models.SlugField(
        'Link adı',
        null=True, blank=True,
        help_text="Bu qismi boş buraxın. Avtomatik doldurulacaq.",
        max_length=500    
    )
    viewed_ips = models.ManyToManyField(
        IP, related_name="blogs", 
        verbose_name='Məqalənin görüntüləndiyi IP ünvanları',
        editable=False
    )
    status = models.CharField(
        max_length=2,
        choices=Status.choices,
        default=Status.PUBLISHED
    )
    is_main = models.BooleanField(
        'Ana məqalə',
        default=False
    )
    objects = models.Manager()
    published = PublishedBlogManager()

    class Meta:
        verbose_name = ('Məqalə')
        verbose_name_plural = ('Məqalələr')
        ordering = ['-created']
        indexes = [
            models.Index(fields=['-created'])
        ]
        
    @property
    def view_count(self):
        return self.viewed_ips.count() if self.viewed_ips else 0
    
    def __str__(self) -> str:
        return self.blog_title
    
    def save(self, *args, **kwargs):
        if not self.slug:
            # İlk slug'ı title'dan oluştur
            base_slug = custom_slugify(self.title)
            slug = base_slug
            counter = 1

            # Aynı slug varsa benzersiz bir slug oluştur
            while Blog.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            self.slug = slug
        super(Blog, self).save(*args, **kwargs)
    
    def clean(self):
        if self.is_main:
            Blog.objects.filter(is_main=True).exclude(pk=self.pk).update(is_main=False)
        return super().clean()