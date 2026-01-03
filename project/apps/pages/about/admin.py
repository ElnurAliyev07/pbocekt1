from django.contrib import admin

from .models import AboutUs, Team, Statistics, Punkt


class SingletonModelAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        """Prevent adding more than one instance."""
        return not self.model.objects.exists()

    def has_delete_permission(self, request, obj=None):
        """Prevent deletion of the singleton instance."""
        return False


class StatisticsInline(admin.TabularInline):  # veya admin.StackedInline
    model = Statistics
    extra = 1  # Boş alan sayısı



class PunktInline(admin.TabularInline):  # veya admin.StackedInline
    model = Punkt
    extra = 1  # Boş alan sayısı


@admin.register(AboutUs)
class AboutUsAdmin(SingletonModelAdmin):
    inlines = [StatisticsInline, PunktInline]


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'profession')
    
admin.site.register(Punkt)
admin.site.register(Statistics)