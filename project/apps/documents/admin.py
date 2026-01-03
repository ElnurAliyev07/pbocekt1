from django.contrib import admin
from django.contrib.contenttypes.admin import GenericTabularInline

from .models import File

admin.site.register(File)



# File için Generic Inline Tanımı
class FileInline(GenericTabularInline):
    model = File
    extra = 1  # Yeni dosya eklemek için boş alan sayısı
    fields = ['file', 'mime_type', 'size', 'user']
    readonly_fields = ['mime_type', 'size', 'user']