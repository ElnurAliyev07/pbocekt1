from django.urls import path
from .views import BlogListAPIView, BlogDetailAPIView, BlogMainAPIView, HeroSectionAPIView

urlpatterns = [
    path('', BlogListAPIView.as_view(), name='blog-list'),
    path('hero/', HeroSectionAPIView.as_view(), name='blog-hero-api'),
    path('popular-blogs/', HeroSectionAPIView.as_view(), name='blog-hero-api'),
    path('main-blog/', BlogMainAPIView.as_view(), name='blog-main'),
    path('<slug:slug>/', BlogDetailAPIView.as_view(), name='blog-detail'),
]
