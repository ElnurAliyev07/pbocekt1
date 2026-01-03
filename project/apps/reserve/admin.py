import nested_admin
from django.contrib import admin

from .models.post import (
    Post, PlatformSpecificSchedule,
    PostMedia, PlatformSpecificScheduleMedia, FetchedPost,
    Hashtag, MentionedUser  # Yeni modelleri import et
)

class PlatformSpecificScheduleMediaInline(nested_admin.NestedStackedInline):
    model = PlatformSpecificScheduleMedia
    extra = 0

class PlatformSpecificScheduleInline(nested_admin.NestedStackedInline):
    model = PlatformSpecificSchedule
    extra = 0
    inlines = [PlatformSpecificScheduleMediaInline]
    filter_horizontal = ('hashtags', 'mentioned_users',)
    readonly_fields = ('published_date', 'last_retry_attempt_at')
    fieldsets = (
        (None, {
            'fields': ('platform', 'content_type', 'content_override', 'first_comment', 'status', 'scheduled_date')
        }),
        ('Content Details', {
            'classes': ('collapse',),
            'fields': ('title', 'description', 'location', 'link')
        }),
        ('Media & Visuals', {
            'classes': ('collapse',),
            'fields': ('cover_image', 'thumbnail', 'duration', 'aspect_ratio', 'slides_count')
        }),
        ('Platform Specifics', {
            'classes': ('collapse',),
            'fields': ('tags_input', 'category', 'music', 'effects')
        }),
        # hashtags and mentioned_users are handled by filter_horizontal
        ('Advanced Publishing Info', {
            'classes': ('collapse',),
            'fields': ('retry_count', 'last_retry_attempt_at', 'error_message', 'publishing_task_id', 'published_date')
        }),
    )

class PostMediaInline(nested_admin.NestedStackedInline):
    model = PostMedia
    extra = 0

@admin.register(Post)
class PostAdmin(nested_admin.NestedModelAdmin):
    list_display = ('id', 'user_display', 'content_snippet', 'is_recurring', 'created_at', 'updated_at')
    list_filter = ('user', 'is_recurring', 'created_at', 'updated_at')
    search_fields = ('content', 'user__username') # Kullanıcı adına göre de arama
    inlines = [PlatformSpecificScheduleInline, PostMediaInline]
    readonly_fields = ('created_at', 'updated_at')

    def user_display(self, obj):
        return obj.user.username if obj.user else "N/A"
    user_display.short_description = 'User'

    def content_snippet(self, obj):
        return (obj.content[:75] + '...') if obj.content and len(obj.content) > 75 else obj.content
    content_snippet.short_description = 'Content'


@admin.register(PlatformSpecificSchedule)
class PlatformSpecificScheduleAdmin(admin.ModelAdmin):
    list_display = ('id', 'post_id_display', 'platform', 'content_type', 'title', 'status', 'scheduled_date', 'published_date', 'location', 'link')
    list_filter = ('platform', 'content_type', 'status', 'scheduled_date', 'category')
    search_fields = ('post__content', 'platform', 'content_override', 'title', 'description', 'tags_input')
    filter_horizontal = ('hashtags', 'mentioned_users',)
    readonly_fields = ('published_date', 'last_retry_attempt_at')
    list_select_related = ('post', 'post__user')
    fieldsets = (
        (None, {
            'fields': ('post', 'platform', 'content_type', 'content_override', 'first_comment', 'status', 'scheduled_date')
        }),
        ('Content Details', {
            'classes': ('collapse',),
            'fields': ('title', 'description', 'location', 'link')
        }),
        ('Media & Visuals', {
            'classes': ('collapse',),
            'fields': ('cover_image', 'thumbnail', 'duration', 'aspect_ratio', 'slides_count')
        }),
        ('Platform Specifics', {
            'classes': ('collapse',),
            'fields': ('tags_input', 'category', 'music', 'effects')
        }),
        ('Engagement', {
            'fields': ('hashtags', 'mentioned_users') # filter_horizontal will render these widgets
        }),
        ('Publishing & Retry Info', {
            'classes': ('collapse',),
            'fields': ('published_date', 'retry_count', 'last_retry_attempt_at', 'error_message', 'publishing_task_id')
        }),
    )

    def post_id_display(self, obj):
        return obj.post.id
    post_id_display.short_description = 'Post ID'


@admin.register(FetchedPost)
class FetchedPostAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'schedule_info',
        'platform_post_id',
        'likes_count',
        'comments_count',
        'shares_count',
        'fetched_date',
        'last_updated_from_platform'
    )
    list_filter = ('schedule__platform', 'fetched_date', 'last_updated_from_platform')
    search_fields = ('platform_post_id', 'caption_fetched', 'schedule__post__content')
    readonly_fields = ('fetched_date', 'last_updated_from_platform')
    list_select_related = ('schedule', 'schedule__post') # Performans için

    def schedule_info(self, obj):
        return f"Schedule ID: {obj.schedule.id} ({obj.schedule.get_platform_display()})"
    schedule_info.short_description = 'Schedule'

@admin.register(Hashtag)
class HashtagAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(MentionedUser)
class MentionedUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'platform_user_id')
    search_fields = ('username', 'platform_user_id')

# PostMedia ve PlatformSpecificScheduleMedia için de basit admin kayıtları eklenebilir
# eğer direkt olarak yönetilmeleri gerekiyorsa.
# Genellikle inline olarak yönetilmeleri yeterlidir.

@admin.register(PostMedia)
class PostMediaAdmin(admin.ModelAdmin):
    list_display = ('id', 'post_id_display', 'file_name')
    search_fields = ('post__id', 'file')
    list_select_related = ('post',)

    def post_id_display(self, obj):
        return obj.post.id if obj.post else "N/A"
    post_id_display.short_description = 'Post ID'

    def file_name(self, obj):
        return obj.file.name if obj.file else "N/A"
    file_name.short_description = 'File Name'


@admin.register(PlatformSpecificScheduleMedia)
class PlatformSpecificScheduleMediaAdmin(admin.ModelAdmin):
    list_display = ('id', 'schedule_id_display', 'file_name')
    search_fields = ('platform_specific_schedule__id', 'file')
    list_select_related = ('platform_specific_schedule', 'platform_specific_schedule__post')

    def schedule_id_display(self, obj):
        return obj.platform_specific_schedule.id if obj.platform_specific_schedule else "N/A"
    schedule_id_display.short_description = 'Schedule ID'
    
    def file_name(self, obj):
        return obj.file.name if obj.file else "N/A"
    file_name.short_description = 'File Name'
