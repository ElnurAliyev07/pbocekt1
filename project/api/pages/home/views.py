from rest_framework.generics import ListAPIView
from drf_spectacular.utils import extend_schema

from apps.pages.home.models import (
    Partner, 
    HeroSection,
    HowToWork,
    Statistics,
    CustomerComment,
    ContactSection,
    ExpertsSection
)
from apps.freelancer.models import FreelancerCategory


from api.pages.home.serializers import HeroSectionSerializer, PartnerSerializer, HowToWorkSerializer, FreelancerCategorySerializer, StatisticsSerializer, CustomerCommentSerializer, ContactSectionSerializer, ExpertsSectionSerializer


@extend_schema(tags=["Home Page"])
class HeroSectionAPIView(ListAPIView):
    queryset = HeroSection.objects.all()[:1]
    serializer_class = HeroSectionSerializer
    

@extend_schema(tags=["Home Page"])
class ContactSectionAPIView(ListAPIView):
    queryset = ContactSection.objects.all()[:1]
    serializer_class = ContactSectionSerializer
    
    
@extend_schema(tags=["Home Page"])
class ExpertsSectionAPIView(ListAPIView):
    queryset = ExpertsSection.objects.all()[:1]
    serializer_class = ExpertsSectionSerializer
    
@extend_schema(tags=["Home Page"])
class PartnerSectionAPIView(ListAPIView):
    queryset = Partner.objects.all()
    serializer_class = PartnerSerializer
    
    
@extend_schema(tags=["Home Page"])
class HowToWorkSectionAPIView(ListAPIView):
    queryset = HowToWork.objects.all()[:4]
    serializer_class = HowToWorkSerializer
    

@extend_schema(tags=["Home Page"])
class FreelancerCategorySectionAPIView(ListAPIView):
    queryset = FreelancerCategory.objects.all()[:7]
    serializer_class = FreelancerCategorySerializer
    

@extend_schema(tags=["Home Page"])
class StatisticsSectionAPIView(ListAPIView):
    queryset = Statistics.objects.all()[:4]
    serializer_class = StatisticsSerializer
    
    
@extend_schema(tags=["Home Page"])
class CustomerCommentsSectionAPIView(ListAPIView):
    queryset = CustomerComment.objects.all()
    serializer_class = CustomerCommentSerializer
    