from rest_framework.generics import ListAPIView, CreateAPIView
from drf_spectacular.utils import extend_schema

from apps.pages.contact.models import (
    Contact, Info
)


from api.pages.contact.serializers import InfoSerializer, ContactSerializer, ContactPostSerializer


@extend_schema(tags=["Contact Page"])
class InfoAPIView(ListAPIView):
    queryset = Info.objects.all()[:1]
    serializer_class = InfoSerializer
    
    
@extend_schema(tags=["Contact Page"])
class ContactPostAPIView(CreateAPIView):
    serializer_class = ContactPostSerializer
