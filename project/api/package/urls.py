from django.urls import path
from .views import (
    PackageListAPIView, 
    PackageDetailAPIView, 
    PackagePortfolioListAPIView,
    PackageSearchAPIView,
    AIPackageInterestAPIView
)

urlpatterns = [
    path('', PackageListAPIView.as_view(), name='package-list-api'),
    path('search/', PackageSearchAPIView.as_view(), name='package-search-api'),
    path('ai-interest/', AIPackageInterestAPIView.as_view(), name='ai-interest-api'),
    path('<slug:slug>/', PackageDetailAPIView.as_view(), name='package-detail-api'),
    path('<slug:slug>/portfolios/', PackagePortfolioListAPIView.as_view(), name='package-portfolios-api'),
]
