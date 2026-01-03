from rest_framework.generics import ListAPIView
from rest_framework import filters

from django_filters.rest_framework import DjangoFilterBackend

from drf_spectacular.utils import extend_schema

from utils.api.pagination.page_number_pagination import CustomPageNumberPagination


from apps.wallet.models import Wallet

from .serializers import WalletSerializer

@extend_schema(tags=['Wallet'])
class WalletListAPIView(ListAPIView):
    queryset = Wallet.objects.all()
    serializer_class = WalletSerializer
    pagination_class = CustomPageNumberPagination
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['description', 'amount', 'date']