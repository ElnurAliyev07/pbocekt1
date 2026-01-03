from django.urls import path
from . import views


urlpatterns = [
    path('', views.SiteSettingsAPIView.as_view(), name='setting-api'),
]
