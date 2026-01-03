from rest_framework import generics
from rest_framework.permissions import IsAdminUser 

from drf_spectacular.utils import extend_schema


from .serializers import SiteSettingsSerializer
from apps.core.models import SiteSettings


@extend_schema(tags=['Settings'])
class SiteSettingsAPIView(generics.RetrieveAPIView):
    queryset = SiteSettings.objects.all()
    serializer_class = SiteSettingsSerializer

    def get_object(self):
        return SiteSettings.objects.first()