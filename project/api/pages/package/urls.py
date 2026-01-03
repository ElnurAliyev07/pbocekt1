from django.urls import path, include

from . import views

urlpatterns = [
    path('hero/', views.HeroSectionAPIView.as_view(), name = 'package-hero-api-view' ),
]
