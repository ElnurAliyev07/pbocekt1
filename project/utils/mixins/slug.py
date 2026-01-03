import re
from django.db import models
from django.utils.text import slugify
from transliterate import translit
from unicodedata import normalize

class SlugMixin(models.Model):
    slug = models.SlugField(blank=True)
    slug_source_field = 'title'  # Default source field, can be overridden in each model

    class Meta:
        abstract = True

    def _generate_slug(self, value):
        # Normalize and transliterate the value
        value = normalize('NFKC', value)
        value = value.replace('ə', 'e').replace('ı', 'i').replace('ç', 'c')
        value = value.replace('ğ', 'g').replace('ş', 's').replace('ü', 'u').replace('ö', 'o')
        transliterated_text = translit(value, 'ru', reversed=True)
        return slugify(transliterated_text)

    def generate_unique_slug(self):
        # Get the source field value for slug generation
        source_value = getattr(self, self.slug_source_field, None)
        if source_value is None:
            raise ValueError(f"{self.__class__.__name__} must have a '{self.slug_source_field}' field for slug generation.")
        
        base_slug = self._generate_slug(source_value)
        slug = base_slug
        model_class = self.__class__

        # Initialize a counter for the suffix
        counter = 1
        # Check for slug uniqueness and add a numeric suffix if there's a conflict
        while model_class.objects.filter(slug=slug).exclude(pk=self.pk).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1

        return slug

    def save(self, *args, **kwargs):
        # Update the slug if the source field has changed or if slug is empty
        source_value = getattr(self, self.slug_source_field)
        new_slug = self.generate_unique_slug() if source_value else None
        if new_slug and (not self.slug or self.slug != new_slug):
            self.slug = new_slug

        super().save(*args, **kwargs)
