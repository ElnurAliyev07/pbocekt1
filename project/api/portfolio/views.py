from rest_framework import generics, permissions
from apps.portfolio.models import Portfolio
from .serializers import UserPortfolioSerializer
from django_filters.rest_framework import DjangoFilterBackend

from utils.api.pagination.page_number_pagination import CustomPageNumberPagination

class PortfolioListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = UserPortfolioSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    queryset = Portfolio.objects.all()
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['user']
    pagination_class = CustomPageNumberPagination

    def get_serializer_class(self):
        if self.request.method == 'POST':
            from .serializers import PortfolioCreateSerializer
            return PortfolioCreateSerializer
        return super().get_serializer_class()

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.order_by('-pk')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class PortfolioRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Portfolio.objects.all()
    serializer_class = UserPortfolioSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_serializer_class(self):
        if self.request.method == 'PUT':
            from .serializers import PortfolioUpdateSerializer
            return PortfolioUpdateSerializer
        return super().get_serializer_class()