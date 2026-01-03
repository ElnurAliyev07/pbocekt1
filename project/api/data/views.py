from rest_framework.viewsets import ModelViewSet

from drf_spectacular.utils import extend_schema

from apps.data.models import DataProfession, DataLanguage, DataUser, File
from .serializers import DataProfessionSerializer, DataLanguageSerializer, DataUserSerializer, FileSerializer


@extend_schema(tags=['Data'])
class DataProfessionViewSet(ModelViewSet):
    queryset = DataProfession.objects.filter(is_active = True).order_by("pk")
    serializer_class = DataProfessionSerializer


@extend_schema(tags=['Data'])
class DataLanguageViewSet(ModelViewSet):
    queryset = DataLanguage.objects.filter(is_active = True).order_by("pk")
    serializer_class = DataLanguageSerializer


@extend_schema(tags=['Data'])
class DataUserViewSet(ModelViewSet):
    queryset = DataUser.objects.all()
    serializer_class = DataUserSerializer

   
@extend_schema(tags=['Data'])
class FileViewSet(ModelViewSet):
    queryset = File.objects.all()
    serializer_class = FileSerializer
