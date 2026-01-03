from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'notifications', views.NotificationViewSet, basename='notification')
router.register(r'notification-types', views.NotificationTypeViewSet, basename='notification-type')
router.register(r'settings', views.NotificationSettingViewSet, basename='notification-settings')

urlpatterns = [
    path('', include(router.urls)),
]
