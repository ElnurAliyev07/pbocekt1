from rest_framework import serializers

from apps.pages.about.models import (
    Punkt, Statistics, AboutUs
)




class PunktSerializer(serializers.ModelSerializer):
    class Meta:
        model = Punkt
        fields = '__all__'
        

class StatisticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Statistics
        fields = '__all__'


class AboutUsSerializer(serializers.ModelSerializer):
    punkts = PunktSerializer(many=True)
    statistic = StatisticsSerializer()
    
    class Meta:
        model = AboutUs
        fields = '__all__'
        
        