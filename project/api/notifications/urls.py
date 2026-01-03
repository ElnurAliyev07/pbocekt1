from django.urls import path, include
from apps.notifications import urls as app_urls

urlpatterns = [
    path('', include(app_urls)),
]
