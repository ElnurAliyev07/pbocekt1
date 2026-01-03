from django.urls import path, include
from . import views

urlpatterns = [
    path('', views.WalletListAPIView.as_view(), name = 'wallet_list')
]

