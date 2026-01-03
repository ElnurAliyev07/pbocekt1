from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.permissions import IsAuthenticated

from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.exceptions import ValidationError
from rest_framework import filters

from django_filters.rest_framework import DjangoFilterBackend


from apps.documents.models import File

from utils.constants.mime_types import SUPPORTED_AUDIO_TYPES, SUPPORTED_DOCUMENT_TYPES, SUPPORTED_IMAGE_TYPES, SUPPORTED_VIDEO_TYPES
from utils.api.pagination.page_number_pagination import CustomPageNumberPagination

from .serializers import FileListSerializer, FilePostSerializer


SUPPORTED_TYPES = {
    "document": SUPPORTED_DOCUMENT_TYPES,
    "video": SUPPORTED_VIDEO_TYPES,
    "image": SUPPORTED_IMAGE_TYPES,
    "audio": SUPPORTED_AUDIO_TYPES,
}

@extend_schema(
    tags=["Documents"],
    parameters=[
        OpenApiParameter(
            name="type",
            description="The type of file to filter by. Allowed values: document, video, image, audio.",
            required=True,
            type=str,
            enum=["document", "video", "image", "audio"],
        )
    ],
)
class FileListCreateView(ListCreateAPIView):
    queryset = File.objects.all()
    serializer_class = FileListSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPageNumberPagination
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ["title"]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return FilePostSerializer
        return super().get_serializer_class()

    def get_queryset(self):
        file_type = self.request.query_params.get("type")
        supported_types = SUPPORTED_TYPES.get(file_type)
        if not supported_types:
            raise ValidationError({"detail": "Geçersiz dosya türü."})
        return File.objects.filter(mime_type__in=supported_types)

    def perform_create(self, serializer):
        file_type = self.request.query_params.get("type")
        supported_types = SUPPORTED_TYPES.get(file_type)
        if not supported_types:
            raise ValidationError({"detail": "Geçersiz dosya türü."})

        file = self.request.FILES.get("file")
        if file and file.content_type not in supported_types:
            raise ValidationError({"detail": f"Desteklenmeyen dosya formatı. Yalnızca {', '.join(supported_types)} formatları destekleniyor."})

        serializer.save(user=self.request.user)

        
@extend_schema(tags=['Documents'])
class FileRetrieveUpdateDestroyView(RetrieveUpdateDestroyAPIView):
    queryset = File.objects.all()
    serializer_class = FileListSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPageNumberPagination
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['title', '']
        
    def get_serializer_class(self):
        if self.request.method == 'POST' :
            self.serializer_class = FilePostSerializer
        return super().get_serializer_class()
  # Gerekirse izinleri özelleştirin.
    
    
