from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import DataProfessionViewSet, DataLanguageViewSet, DataUserViewSet, FileViewSet

router = DefaultRouter()
router.register(r'professions', DataProfessionViewSet, basename='profession')
router.register(r'languages', DataLanguageViewSet, basename='language')
router.register(r'users', DataUserViewSet, basename='user')
router.register(r'files', FileViewSet, basename='file')

urlpatterns = [
    path('', include(router.urls)),
]
