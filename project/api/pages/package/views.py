from rest_framework.generics import ListAPIView
from drf_spectacular.utils import extend_schema

from apps.package.models import (
    HeroSection,
)


from api.pages.package.serializers import HeroSectionSerializer
@extend_schema(tags=["Package Page"])
class HeroSectionAPIView(ListAPIView):
    queryset = HeroSection.objects.all()[:1]
    serializer_class = HeroSectionSerializer
    
