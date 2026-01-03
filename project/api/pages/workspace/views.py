from rest_framework.generics import ListAPIView
from drf_spectacular.utils import extend_schema

from apps.pages.workspace_page.models import (
    HeroSection,
    ContactSection
)


from api.pages.workspace.serializers import HeroSectionSerializer, ContactSectionSerializer
@extend_schema(tags=["Workspace Page"])
class HeroSectionAPIView(ListAPIView):
    queryset = HeroSection.objects.all()[:1]
    serializer_class = HeroSectionSerializer
    

@extend_schema(tags=["Workspace Page"])
class ContactSectionAPIView(ListAPIView):
    queryset = ContactSection.objects.all()[:1]
    serializer_class = ContactSectionSerializer