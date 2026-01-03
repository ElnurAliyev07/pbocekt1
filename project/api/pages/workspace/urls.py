from django.urls import path, include

from . import views

urlpatterns = [
    path('hero/', views.HeroSectionAPIView.as_view(), name = 'workspace-hero-api-view' ),
    path('contact/', views.ContactSectionAPIView.as_view(), name = 'workspace-contact-api-view' ),
]
