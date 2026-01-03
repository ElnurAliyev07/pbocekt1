from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse

from .models import (
    Package, PackageCategory, PackageRequirement, Portfolio, 
    HeroSection, PackageFreelancerProfession,
    PackageRequest, PackageFreelancerInvitation
)

admin.site.register(PackageCategory)


class PackageRequirementInline(admin.TabularInline):
    model = PackageRequirement
    extra = 1

class PortfolioInline(admin.TabularInline):
    model = Portfolio
    extra = 1

class PackageFreelancerProfessionInline(admin.TabularInline):
    model = PackageFreelancerProfession
    extra = 1
    
class PackageFreelancerInvitationInline(admin.TabularInline):
    model = PackageFreelancerInvitation
    extra = 0
    readonly_fields = ('created_at', 'responded_at', 'response_message')
    fields = ('freelancer', 'status', 'message', 'response_message', 'created_at', 'responded_at')
    can_delete = False


@admin.register(Package)
class PackageAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'period', 'status', 'display_freelancer_count', 'created')
    list_filter = ('status', 'category', 'created')
    search_fields = ('name', 'description')
    list_editable = ('status',)
    readonly_fields = ('slug', 'created', 'updated')
    
    inlines = [
        PackageRequirementInline, 
        PortfolioInline, 
        PackageFreelancerProfessionInline,
        PackageFreelancerInvitationInline
    ]
    
    fieldsets = (
        ('Əsas Məlumatlar', {
            'fields': ('name', 'slug', 'category', 'cover_image', 'description')
        }),
        ('Qiymət və Müddət', {
            'fields': ('price', 'price_min', 'price_max', 'period')
        }),
        ('Status', {
            'fields': ('status',)
        }),
        ('Tarixlər', {
            'fields': ('created', 'updated'),
            'classes': ('collapse',)
        }),
    )
    
    def display_freelancer_count(self, obj):
        accepted = obj.freelancer_invitations.filter(status='accepted').count()
        total = obj.freelancer_invitations.count()
        if accepted == total and total > 0:
            color = 'green'
        elif accepted > 0:
            color = 'orange'
        else:
            color = 'red'
        return format_html(
            '<span style="color: {};">{}/{}</span>',
            color, accepted, total
        )
    display_freelancer_count.short_description = 'Freelancer (qəbul/cəmi)'
    # filter_horizontal = ('freelancer_professions', )
    
    

class SingletonModelAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        """Prevent adding more than one instance."""
        return not self.model.objects.exists()

    def has_delete_permission(self, request, obj=None):
        """Prevent deletion of the singleton instance."""
        return False


@admin.register(HeroSection)
class HeroSectionAdmin(SingletonModelAdmin):
    pass


@admin.register(PackageRequest)
class PackageRequestAdmin(admin.ModelAdmin):
    list_display = ('package_name', 'contact_name', 'contact_email', 'display_price', 'display_period', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('package_name', 'contact_name', 'contact_email', 'contact_phone')
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('status',)
    
    def display_price(self, obj):
        return f"{obj.price} AZN"
    display_price.short_description = 'Qiymət'
    
    def display_period(self, obj):
        return f"{obj.period} gün"
    display_period.short_description = 'Müddət'
    
    fieldsets = (
        ('Paket Məlumatları', {
            'fields': ('package_name', 'description', 'price', 'period')
        }),
        ('Əlaqə Məlumatları', {
            'fields': ('user', 'contact_name', 'contact_email', 'contact_phone', 'additional_notes')
        }),
        ('Status', {
            'fields': ('status', 'approved_package')
        }),
        ('Tarixlər', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['approve_and_create_package']
    
    def approve_and_create_package(self, request, queryset):
        """Seçilmiş müraciətləri təsdiqləyib paket yarat"""
        for req in queryset.filter(status='pending'):
            # Paket yarat
            package = Package.objects.create(
                name=req.package_name,
                description=req.description,
                price=req.price,
                period=req.period,
                status='pending_freelancers'
            )
            
            # Müraciəti yenilə
            req.status = 'approved'
            req.approved_package = package
            req.save()
            
        self.message_user(request, f"{queryset.count()} müraciət təsdiqləndi və paket yaradıldı.")
    approve_and_create_package.short_description = "Seçilmişləri təsdiqləyib paket yarat"


@admin.register(PackageFreelancerInvitation)
class PackageFreelancerInvitationAdmin(admin.ModelAdmin):
    list_display = ('package', 'freelancer', 'status', 'invited_by', 'created_at', 'responded_at')
    list_filter = ('status', 'created_at')
    search_fields = ('package__name', 'freelancer__first_name', 'freelancer__last_name', 'freelancer__email')
    readonly_fields = ('created_at', 'responded_at')
    
    fieldsets = (
        ('Dəvət Məlumatları', {
            'fields': ('package', 'freelancer', 'invited_by', 'message')
        }),
        ('Status', {
            'fields': ('status', 'response_message')
        }),
        ('Tarixlər', {
            'fields': ('created_at', 'responded_at'),
            'classes': ('collapse',)
        }),
    )
