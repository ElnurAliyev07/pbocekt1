from rest_framework import serializers

from apps.blog.models import Blog, BlogTag, BlogCategory, HeroSection



class BlogCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = BlogCategory
        fields = "__all__"


class BlogTagSerializer(serializers.ModelSerializer):
    class Meta:
        model = BlogTag
        fields = "__all__"


class BlogSerializer(serializers.ModelSerializer):
    tag = BlogTagSerializer(many = True, read_only = True)
    category = BlogCategorySerializer(read_only = True)
    class Meta:
        model = Blog
        fields = ('blog_title', 'slug', 'blog_content', 'blog_image', 'status', 'created', 'updated', 'view_count', 'tag', 'category')
        

class HeroSectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = HeroSection
        fields = "__all__"