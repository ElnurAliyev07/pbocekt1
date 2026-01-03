from rest_framework.generics import ListAPIView
from drf_spectacular.utils import extend_schema


from apps.pages.about.models import AboutUs, Statistics
from .serializers import AboutUsSerializer, StatisticsSerializer



@extend_schema(tags=["About Page"])
class AboutAPIView(ListAPIView):
    queryset = AboutUs.objects.all()
    serializer_class = AboutUsSerializer
    
    
@extend_schema(tags=["About Page"])
class StatisticsAPIView(ListAPIView):
    queryset = Statistics.objects.all()
    serializer_class = StatisticsSerializer