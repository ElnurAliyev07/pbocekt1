from django.contrib import admin

from .models import InstagramAccount, SocialAccount

class InstagramAccountInline(admin.StackedInline):
    model = InstagramAccount
    extra = 0
    fields = (
        'username',
        'display_name',
        'business_account_id',
        'followers_count',
        'media_count',
        'biography',
        'profile_picture_url',

        'access_token',
        'refresh_token',
        'token_expires_at'
    )


@admin.register(SocialAccount)
class SocialAccountAdmin(admin.ModelAdmin):
    list_display = ('platform', 'platform_user_id', 'status', 'user', 'created_at')
    list_filter = ('platform', 'status', 'created_at')
    search_fields = ('platform_user_id', )
    readonly_fields = ('created_at', 'updated_at')
    inlines = [InstagramAccountInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'platform', 'planning', 'platform_user_id', 'status')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

