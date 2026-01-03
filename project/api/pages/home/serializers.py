from rest_framework import serializers

from apps.pages.home.models import (
    Partner, 
    HeroSection,
    HowToWork,
    Statistics,
    CustomerComment,
    ContactSection,
    ExpertsSection,
    Punkt
)
from apps.freelancer.models import FreelancerCategory


class HeroSectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = HeroSection
        fields = "__all__"
        


class PunktSerializer(serializers.ModelSerializer):
    class Meta:
        model = Punkt
        fields = "__all__"
        

class ExpertsSectionSerializer(serializers.ModelSerializer):
    punkts = PunktSerializer(many=True, read_only=True)
    class Meta:
        model = ExpertsSection
        fields = "__all__"
        
        
class ContactSectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactSection
        fields = "__all__"
        
        
class PartnerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Partner
        fields = "__all__"
        
    
class HowToWorkSerializer(serializers.ModelSerializer):
    class Meta:
        model = HowToWork
        fields = "__all__"
        
        
class FreelancerCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = FreelancerCategory
        fields = "__all__"
        
        
class StatisticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Statistics
        fields = "__all__"
        
    
class CustomerCommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerComment
        fields = "__all__"