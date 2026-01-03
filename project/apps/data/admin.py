from django.contrib import admin

from .models import DataLanguage, DataProfession, DataUser, DataCategory, File


@admin.register(DataProfession)
class DataProfessionAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_active')  # Liste görünümünde gösterilecek alanlar
    list_filter = ('is_active',)  # Filtreleme için kullanılacak alanlar
    search_fields = ('title',)  # Arama yapılacak alanlar
    ordering = ('id',)  # Sıralama düzeni
    list_editable = ('is_active',)  # Liste görünümünde düzenlenebilir alanlar


@admin.register(DataLanguage)
class DataLanguageAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('title',)
    ordering = ('id',)
    list_editable = ('is_active',)

admin.site.register(DataCategory)

@admin.register(DataUser)
class DataUserAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'phone', 'price', 'portfolio', 'created', 'updated')
    search_fields = ('full_name', 'email', 'phone')
    list_filter = ('categories', 'professions', 'languages', 'created', 'updated')  # Tarih filtreleme için ekledik
    filter_horizontal = ('professions', 'languages', 'categories')  # ManyToMany alanları için
    readonly_fields = ('created', 'updated', 'file')  # Sadece görüntülenebilir alanlar

    fieldsets = (
        ("Personal Information", {
            "fields": ('full_name', 'email', 'phone')
        }),
        ("Professional Details", {
            "fields": ('categories', 'professions', 'education', 'experience', 'price', 'languages')
        }),
        ("Portfolio", {
            "fields": ('portfolio', 'file', 'message')
        }),
        ("Timestamps", {  # Zaman damgaları için ayrı bir grup
            "fields": ('created', 'updated')
        }),
    )


@admin.register(File)
class FileAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        """Prevent adding more than one instance."""
        return not self.model.objects.exists()