from django.contrib import admin
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.utils.html import format_html

from .models import (
    BlogCategory,
    BlogTag,
    BlogComment,
    Blog,
    IP,
    HeroSection
)


@admin.action(description="Mark selected items as DRAFT")
def make_draft(self, request, queryset):
    app_name = self.model._meta.app_label
    queryset.update(status=self.model.Status.DRAFT)
    self.message_user(request, f"Selected items have been marked as DRAFT in the {app_name} app.")

@admin.action(description="Mark selected items as PUBLISHED")
def make_published(self, request, queryset):
    app_name = self.model._meta.app_label
    queryset.update(status=self.model.Status.PUBLISHED)
    self.message_user(request, f"Selected items have been marked as PUBLISHED in the {app_name} app.")


@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    list_display = (
        'blog_title', 'display_blog_img',
        'view_count',
        'show_comments_count',
        'status', 'created_date',
    )
    list_filter = (
        'created', 'status',
        'category', 'tag'
    )
    search_fields = (
        'blog_title', 'blog_content', 
        'tag__tag_name'
    )
    ordering = ('-updated', 'blog_title')
    date_hierarchy = 'created'
    list_per_page = 20
    actions =(make_draft, make_published)
    readonly_fields = ('slug',)

  

    def display_blog_img(self, obj):
        image = obj.blog_image.url
        if image:
            raw_html = f'<img style="width:70px;height:auto;" src="{image}">'
            return format_html(raw_html)
    display_blog_img.short_description = 'Cover foto'

    

    def show_comments_count(self, obj):
        result = BlogComment.objects.filter(blog=obj).count()
        return result
    show_comments_count.short_description = 'RƏYLƏRİN SAYI'


@admin.register(BlogComment)
class BlogCommentAdmin(admin.ModelAdmin):
    list_display = (
        'get_comment', 'display_blog',
        'display_comment_author', 
        'status', 'created_date',
    )
    list_filter = (
        'created', 'status'
    )
    search_fields = (
        'comment_text',
    )
    ordering = ('-updated', 'comment_text')
    date_hierarchy = 'created'
    list_per_page = 20
    actions =(make_draft, make_published)
    readonly_fields = ('comment_author',)
    autocomplete_fields = ('blog', )

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.comment_author = request.user
        super().save_model(request, obj, form, change)

    def display_blog(self, obj):
        url = reverse("admin:blogs_blog_change", args=[obj.blog.id])
        link = '<a style="color: blue;" href="%s">%s</a>' % (
            url, 
            obj.blog.blog_title
        )
        return mark_safe(link)
    display_blog.short_description = 'Bloq'

    def display_comment_author(self, obj):
        url = reverse("admin:auth_user_change", args=[obj.comment_author.id])
        link = '<a style="color: red;" href="%s">%s</a>' % (
            url, 
            obj.comment_author.get_full_name()
        )
        return mark_safe(link)
    display_comment_author.short_description = 'Müəllif'

    def get_comment(self, obj):
        return obj.truncated_comment
    get_comment.short_description = 'Comment'

admin.site.register(BlogCategory)
admin.site.register(BlogTag)
admin.site.register(IP)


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