from django.db import models
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.contrib.auth import get_user_model

from utils.models.base_model import BaseModel


from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey

import mimetypes

User =  get_user_model()


class File(BaseModel):
    title = models.CharField(max_length=255, blank=True)  # Yeni 'title' alanı
    file = models.FileField(upload_to='uploads/')
    mime_type = models.CharField(max_length=255, blank=True)
    size = models.BigIntegerField(null=True, blank=True)

    # Generic Relation Fields
    content_type = models.ForeignKey(ContentType, on_delete=models.SET_NULL, null=True, blank=True)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')

    user = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='files', null=True, blank=True)

    def save(self, *args, **kwargs):
        # Generate title if not set
        if not self.title:
            if self.file:
                base_title = self.file.name.split("/")[-1]
                self.title = base_title
            else:
                self.title = "Unnamed File"
        
        # Populate MIME type and size
        if self.file:
            # Use mimetypes to determine the MIME type
            mime_type, _ = mimetypes.guess_type(self.file.name)
            self.mime_type = mime_type or "application/octet-stream"  # Default MIME type
            self.size = self.file.size

        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    
    
    @property
    def related_object_display(self):
        """İlişkide olduğu modelin temsilini döndürür."""
        if self.content_object:
            return str(self.content_object)
        return "No related object"
    
 