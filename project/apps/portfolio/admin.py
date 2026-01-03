from django.contrib import admin
from .models import Portfolio, PortfolioMedia

class PortfolioMediaInline(admin.TabularInline):
    model = PortfolioMedia
    extra = 1

@admin.register(Portfolio)
class PortfolioAdmin(admin.ModelAdmin):
    inlines = [PortfolioMediaInline]

@admin.register(PortfolioMedia)
class PortfolioMediaAdmin(admin.ModelAdmin):
    list_display = ('portfolio', 'is_main', 'uploaded_at')
