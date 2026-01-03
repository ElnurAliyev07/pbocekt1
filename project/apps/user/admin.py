from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.utils.html import format_html
from django.core.exceptions import ValidationError

from .models import CustomUser, Profile, OTP, ProfileProfession, Profession, Language, UserLanguage, Skill, Education, Experience, ProfileSalaryType


@admin.action(description="Ban selected users")
def make_ban(self, request, queryset):
    queryset.update(is_banned=True)


class CustomUserAdmin(BaseUserAdmin):
    model = CustomUser
    ordering = ('email', '-created')
    list_display = ('id', 'email', 'first_name', 'last_name', 'is_staff', 'is_active', 'is_banned', 'is_verified')
    list_filter = ('is_staff', 'is_active', 'is_verified')
    readonly_fields = ('slug', )
    actions = (make_ban,)
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'slug')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'is_banned', 'is_verified', 'user_permissions', 'groups')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'first_name', 'last_name', 'is_verified', 'is_active', 'is_staff', 'is_superuser'),
        }),
    )
    search_fields = ('email',)
    filter_horizontal = ('user_permissions', 'groups')
    list_per_page = 20

admin.site.register(CustomUser, CustomUserAdmin)

@admin.register(Profession)
class ProfessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)
    
    

@admin.register(Language)
class LanguageAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin): 
    list_display = ('id', 'name')
    search_fields = ('name',)
    


# ProfileProfession Inline (Ara Tablo)
class ProfileProfessionInline(admin.TabularInline):
    model = ProfileProfession
    extra = 1  # Yeni meslek eklemek için boş alan sayısı
    autocomplete_fields = ['profession']
    fields = ['profession', 'is_main']
    show_change_link = True


class UserLanguageInline(admin.TabularInline):
    model = UserLanguage
    extra = 1
    autocomplete_fields = ['language']
    fields = ['language', 'level']
    show_change_link = True
    

class SkillInline(admin.TabularInline): 
    model = Skill   
    extra = 1
    

class ExperienceInline(admin.TabularInline): 
    model = Experience   
    extra = 1


class EducationInline(admin.TabularInline): 
    model = Education   
    extra = 1


class ProfileSalaryTypeInline(admin.TabularInline):
    model = ProfileSalaryType
    extra = 1
    fields = ('salary_type', 'amount', 'is_visible')
    show_change_link = True


@admin.register(Profile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = (
        '__str__',
        'display_image',
        'is_freelancer',
        'phone_number',
        'rating',
        'display_user'
    )
    list_filter = ('is_freelancer', 'created', 'gender')
    search_fields = (
        'description',
        'user__first_name',
        'user__last_name',
        'user__email',
        'phone_number'
    )
    ordering = ('-updated',)
    date_hierarchy = 'created'
    list_per_page = 20
    list_editable = ('is_freelancer',)
    # readonly_fields = ('user', 'instagram_username')
    inlines = [ProfileProfessionInline, UserLanguageInline, SkillInline, EducationInline, ExperienceInline, ProfileSalaryTypeInline]
    
    fieldsets = (
        ('İstifadəçi Məlumatı', {
            'fields': ('user',)
        }),
        ('Şəxsi Məlumatlar', {
            'fields': ('image', 'background_image', 'description', 'gender', 'date_of_birth', 'location')
        }),
        ('Əlaqə Məlumatları', {
            'fields': ('phone_number', 'facebook_link', 'instagram_link', 'tiktok_link', 'youtube_link')
        }),
        ('Freelancer Məlumatları', {
            'fields': ('is_freelancer', 'rating'),
            'classes': ('collapse',)
        }),
    )
    

    def display_user(self, obj):
        url = reverse("admin:user_customuser_change", args=[obj.user.id if obj.user else None])
        link = '<a style="color: red;" href="%s">%s</a>' % (
            url, 
            obj.user
        )
        return mark_safe(link)
    display_user.short_description = 'İstifadəçi'

    def display_image(self, obj):
        if obj.image and hasattr(obj.image, 'url'):
            return format_html(
                '<img style="width:80px;height:80px; object-fit:cover; border-radius: 100%;" src="{}" />',
                obj.image.url
            )
        return "-"
    display_image.short_description = "Foto"

    # def has_add_permission(self, request, obj=None):
    #     return False 

    # def has_change_permission(self, request, obj=None):
    #     return False






@admin.register(OTP)
class OTPAdmin(admin.ModelAdmin):
    list_display = ('otp', 'is_used')
    list_filter = ('is_used', )
    readonly_fields = ('otp', 'is_used', 'user', 'expires_at')