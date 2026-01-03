from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.exceptions import NotFound

from drf_spectacular.utils import extend_schema

from utils.api.pagination.page_number_pagination import CustomPageNumberPagination

from apps.blog.models import Blog, HeroSection

from .serializers import BlogSerializer, HeroSectionSerializer


@extend_schema(tags=['Blogs'])
class BlogListAPIView(ListAPIView):
    queryset = Blog.objects.all()
    serializer_class = BlogSerializer
    pagination_class = CustomPageNumberPagination
 
 
@extend_schema(tags=['Blogs'])
class PopularBlogListAPIView(ListAPIView):
    queryset = Blog.objects.all().order_by('-viewed_ips__count')[:3]
    serializer_class = BlogSerializer
 
 
 
@extend_schema(tags=['Blogs'])
class BlogDetailAPIView(RetrieveAPIView):
    queryset = Blog.objects.all()
    serializer_class = BlogSerializer
    lookup_field ='slug'
 
 
@extend_schema(tags=['Blogs'])
class BlogMainAPIView(RetrieveAPIView):
    queryset = Blog.objects.all()
    serializer_class = BlogSerializer

    def get_object(self):
        try:
            blog = Blog.objects.filter(is_main = True)
            if blog.exists():
                return blog.first()
            else:
                return Blog.objects.all().order_by("-viewed_ips").first()
            
        except Blog.DoesNotExist:
            raise NotFound("Blog not found.")
        
        
        
@extend_schema(tags=["Blogs"])
class HeroSectionAPIView(ListAPIView):
    queryset = HeroSection.objects.all()[:1]
    serializer_class = HeroSectionSerializer