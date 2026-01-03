from django.urls import path
from .views import PortfolioListCreateAPIView, PortfolioRetrieveUpdateDestroyAPIView

urlpatterns = [
    path('', PortfolioListCreateAPIView.as_view(), name='portfolio-list-create'),
    path('<int:pk>/', PortfolioRetrieveUpdateDestroyAPIView.as_view(), name='portfolio-detail'),
]
