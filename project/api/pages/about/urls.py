from django.urls import path, include

from . import views

urlpatterns = [
    path('', views.AboutAPIView.as_view(), name = 'about'),
]
