from django.contrib import admin

from .models import FreelancerCategory, FreelancerProfession

@admin.register(FreelancerCategory)
class FreeLancerCategoryAdmin(admin.ModelAdmin):
    readonly_fields = ('slug', )

admin.site.register(FreelancerProfession)