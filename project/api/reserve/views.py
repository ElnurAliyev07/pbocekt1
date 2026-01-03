from rest_framework.generics import ListAPIView, CreateAPIView, UpdateAPIView, DestroyAPIView, ListCreateAPIView, RetrieveAPIView
from rest_framework.views import APIView
from rest_framework.response import Response

from drf_spectacular.utils import extend_schema
from rest_framework import status, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend

from apps.reserve.models import Post, PostMedia, PlatformSpecificSchedule

from utils.api.mixins.response import CustomResponseMixin

from .serializers import ReservePostSerializer, ReservePostCreateSerializer, PostMediaCreateSerializer, ReservePostUpdateSerializer
from .filters import ReservePostFilter



@extend_schema(tags=['Reserve-Post'])
class ReservePostListCreateAPIView(ListCreateAPIView):
    queryset = Post.objects.all()
    serializer_class = ReservePostCreateSerializer
    filterset_class = ReservePostFilter
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]

    def get_serializer_class(self):
        if self.request.method == 'GET' :
            self.serializer_class = ReservePostSerializer
        return super().get_serializer_class()

    def perform_create(self, serializer):
        instance = serializer.save()
        # Update related schedule status
        if hasattr(instance, 'planning_post'):
            instance.planning_post.status = 'scheduled'
            instance.planning_post.save()
        return instance


@extend_schema(tags=['Reserve-Post'])
class ReservePostDetailAPIView(RetrieveAPIView):
    queryset = Post.objects.all()
    serializer_class = ReservePostCreateSerializer
    filterset_class = ReservePostFilter
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]

    def get_serializer_class(self):
        if self.request.method == 'GET' :
            self.serializer_class = ReservePostSerializer
        return super().get_serializer_class()

    def perform_create(self, serializer):
        instance = serializer.save()
        # Update related schedule status
        if hasattr(instance, 'planning_post'):
            instance.planning_post.status = 'scheduled'
            instance.planning_post.save()
        return instance
    
    
@extend_schema(tags=['Reserve-Post'])
class ReservePostMediaCreateView(CreateAPIView):
    queryset = PostMedia.objects.all()
    serializer_class = PostMediaCreateSerializer
    permission_classes = [permissions.IsAuthenticated,]

@extend_schema(tags=['Reserve-Post'])
class ReservePostMediaDeleteView(CustomResponseMixin, DestroyAPIView):
    queryset = PostMedia.objects.all()
    permission_classes = [permissions.IsAuthenticated,]

@extend_schema(tags=['Reserve-Post'])
class ReservePostUpdateAPIView(UpdateAPIView):
    queryset = Post.objects.all()
    serializer_class = ReservePostCreateSerializer
    permission_classes = [permissions.IsAuthenticated,]


