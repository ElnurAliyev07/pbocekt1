from django.urls import path, include

from . import views

urlpatterns = [
    path('info/', views.InfoAPIView.as_view(), name = 'contact-info-api-view' ),
    path('send-message/', views.ContactPostAPIView.as_view(), name = 'contact-post-api-view' ),
]
