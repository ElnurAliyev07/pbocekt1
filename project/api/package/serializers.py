from rest_framework import serializers
from django.contrib.auth import get_user_model

from apps.package.models import Package, PackageCategory, Portfolio, PackageRequirement, PackageFreelancerProfession
from apps.freelancer.models.freelancer_profession import FreelancerProfession

User = get_user_model()


class PackageCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = PackageCategory
        fields = ['name']
    

class FreelancerProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = FreelancerProfession
        fields = ['name']


class PortfolioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Portfolio
        fields = ['id', 'name', 'cover_image', 'link']
        

class PackageRequirementSerializer(serializers.ModelSerializer):
    class Meta:
        model = PackageRequirement
        fields = ['id', 'requirement']
        

class PackageFreelancerProfessionSerializer(serializers.ModelSerializer):
    freelancer_profession = FreelancerProfessionSerializer(read_only=True)
    freelancer_count = serializers.SerializerMethodField()
    average_rating = serializers.SerializerMethodField()
    
    class Meta:
        model = PackageFreelancerProfession
        fields = ['id', 'freelancer_profession', 'price', 'freelancer_count', 'average_rating']
    
    def get_freelancer_count(self, obj):
        """Get count of freelancers with this profession"""
        # Count users who have this profession in their profile
        # and are marked as freelancers
        count = User.objects.filter(
            user_profile__is_freelancer=True,
            user_profile__profile_professions__profession__name=obj.freelancer_profession.name
        ).distinct().count()
        
        # If no freelancers found, return total users with this profession
        if count == 0:
            count = User.objects.filter(
                user_profile__profile_professions__profession__name=obj.freelancer_profession.name
            ).distinct().count()
        
        return count
    
    def get_average_rating(self, obj):
        """Get average rating of freelancers with this profession"""
        from django.db.models import Avg
        
        # Get average rating from users with this profession
        result = User.objects.filter(
            user_profile__is_freelancer=True,
            user_profile__profile_professions__profession__name=obj.freelancer_profession.name,
            user_profile__rating__isnull=False
        ).aggregate(avg_rating=Avg('user_profile__rating'))
        
        avg = result.get('avg_rating')
        
        # If no rating found for freelancers, try all users with this profession
        if not avg:
            result = User.objects.filter(
                user_profile__profile_professions__profession__name=obj.freelancer_profession.name,
                user_profile__rating__isnull=False
            ).aggregate(avg_rating=Avg('user_profile__rating'))
            avg = result.get('avg_rating')
        
        return round(avg, 1) if avg else 4.5



class PackageSerializer(serializers.ModelSerializer):
    """Base package serializer"""
    category = PackageCategorySerializer(read_only=True)
    package_freelancer_professions = PackageFreelancerProfessionSerializer(many=True, read_only=True)
    package_requirements = PackageRequirementSerializer(many=True, read_only=True)
    package_portfolios = PortfolioSerializer(many=True, read_only=True)
    
    class Meta:
        model = Package
        fields = [
            'id', 
            'name',
            'slug',
            'cover_image',
            'category',
            'package_freelancer_professions',
            'description',
            'price',
            'period',
            'rating',
            'price_range',
            'freelancer_count',
            'package_requirements',
            'package_portfolios'
        ]


class PackageSearchSerializer(serializers.ModelSerializer):
    """Serializer for search results"""
    package_freelancer_professions = PackageFreelancerProfessionSerializer(many=True, read_only=True)
    freelancer_count = serializers.SerializerMethodField()
    rating = serializers.SerializerMethodField()
    is_ai_suggested = serializers.BooleanField(default=False)
    price_range = serializers.SerializerMethodField()
    
    class Meta:
        model = Package
        fields = [
            'id', 'name', 'slug', 'description', 'price',
            'price_range', 'period', 'rating', 'freelancer_count',
            'package_freelancer_professions', 'is_ai_suggested'
        ]
    
    def get_freelancer_count(self, obj):
        """Calculate total freelancer count for this package across all professions"""
        if hasattr(obj, '_freelancer_count'):
            return obj._freelancer_count
        
        # Get all profession names for this package
        profession_names = [
            pfp.freelancer_profession.name 
            for pfp in obj.package_freelancer_professions.all()
        ]
        
        if not profession_names:
            return 0
        
        # Count unique freelancers who have any of these professions
        from django.db.models import Q
        query = Q()
        for prof_name in profession_names:
            query |= Q(user_profile__profile_professions__profession__name=prof_name)
        
        count = User.objects.filter(
            query,
            user_profile__is_freelancer=True
        ).distinct().count()
        
        # If no freelancers found, try without is_freelancer filter
        if count == 0:
            count = User.objects.filter(query).distinct().count()
        
        return count
    
    def get_rating(self, obj):
        """Get average rating for this package based on freelancers"""
        from django.db.models import Avg, Q
        
        # Get all profession names for this package
        profession_names = [
            pfp.freelancer_profession.name 
            for pfp in obj.package_freelancer_professions.all()
        ]
        
        if not profession_names:
            return 4.5
        
        # Build query for all professions
        query = Q()
        for prof_name in profession_names:
            query |= Q(user_profile__profile_professions__profession__name=prof_name)
        
        # Get average rating from freelancers with these professions
        result = User.objects.filter(
            query,
            user_profile__is_freelancer=True,
            user_profile__rating__isnull=False
        ).aggregate(avg_rating=Avg('user_profile__rating'))
        
        avg = result.get('avg_rating')
        
        # If no rating found, try without is_freelancer filter
        if not avg:
            result = User.objects.filter(
                query,
                user_profile__rating__isnull=False
            ).aggregate(avg_rating=Avg('user_profile__rating'))
            avg = result.get('avg_rating')
        
        return round(avg, 1) if avg else 4.5
    
    def get_price_range(self, obj):
        """Format price range"""
        if obj.price:
            return None
        elif obj.price_min and obj.price_max:
            return f"{obj.price_min}-{obj.price_max}"
        return None
    
    def to_representation(self, instance):
        """Customize representation - truncate description"""
        data = super().to_representation(instance)
        
        if data.get('description'):
            desc = data['description']
            if len(desc) > 200:
                data['description'] = desc[:200] + '...'
        
        return data



class PackageDetailSerializer(serializers.ModelSerializer):
    """Serializer for detail view"""
    category = serializers.CharField(source='category.name', read_only=True)
    requirements = serializers.SerializerMethodField()
    portfolios = serializers.SerializerMethodField()
    freelancers = serializers.SerializerMethodField()
    is_ai_suggested = serializers.BooleanField(default=False)
    
    class Meta:
        model = Package
        fields = [
            'id', 'name', 'description', 'price', 'period',
            'category', 'requirements', 'portfolios', 'freelancers',
            'is_ai_suggested'
        ]
    
    def get_requirements(self, obj):
        """Get list of requirements"""
        return [r.requirement for r in obj.package_requirements.all()]
    
    def get_portfolios(self, obj):
        """Get portfolio image URLs"""
        return [p.cover_image.url for p in obj.package_portfolios.all()[:3]]
    
    def get_freelancers(self, obj):
        """Get related freelancers"""
        from .services import DetailService
        return DetailService.get_related_freelancers(obj, limit=5)


class SearchRequestSerializer(serializers.Serializer):
    """Serializer for validating search request input"""
    query = serializers.CharField(max_length=200, required=False, allow_blank=True)
    category = serializers.CharField(max_length=100, required=False, allow_blank=True)
    price_min = serializers.FloatField(min_value=0, required=False, allow_null=True)
    price_max = serializers.FloatField(min_value=0, required=False, allow_null=True)
    duration_min = serializers.IntegerField(min_value=1, required=False, allow_null=True)
    duration_max = serializers.IntegerField(min_value=1, required=False, allow_null=True)
    page = serializers.IntegerField(min_value=1, default=1)
    page_size = serializers.IntegerField(min_value=1, max_value=50, default=6)
    detail_slug = serializers.CharField(max_length=200, required=False, allow_blank=True)
    ai_suggest = serializers.BooleanField(default=False)
    
    def validate(self, data):
        """Validate price and duration ranges"""
        price_min = data.get('price_min')
        price_max = data.get('price_max')
        if price_min is not None and price_max is not None:
            if price_min > price_max:
                raise serializers.ValidationError({
                    "price_min": "Minimum qiymət maksimum qiymətdən böyük ola bilməz"
                })
        
        duration_min = data.get('duration_min')
        duration_max = data.get('duration_max')
        if duration_min is not None and duration_max is not None:
            if duration_min > duration_max:
                raise serializers.ValidationError({
                    "duration_min": "Minimum müddət maksimum müddətdən böyük ola bilməz"
                })
        
        return data


class AIInterestSerializer(serializers.Serializer):
    """Serializer for AI package interest form"""
    package_name = serializers.CharField(max_length=255)
    name = serializers.CharField(max_length=100)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=20)
    message = serializers.CharField(max_length=1000, required=False, allow_blank=True)
    # AI paket məlumatları (opsional)
    package_price = serializers.DecimalField(max_digits=10, decimal_places=2, required=False, allow_null=True)
    package_period = serializers.IntegerField(required=False, allow_null=True)
    package_description = serializers.CharField(max_length=2000, required=False, allow_blank=True)
    
    def validate_phone(self, value):
        """Validate phone number format - flexible validation"""
        import re
        
        # Remove spaces, dashes, and parentheses
        cleaned = value.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        
        # Check if it's a valid Azerbaijani phone format
        # Accepts: +994501234567, 994501234567, 0501234567, 501234567
        if re.match(r'^(\+994|994|0)?(50|51|55|70|77|99|10|12)\d{7}$', cleaned):
            return value
        
        raise serializers.ValidationError(
            "Telefon nömrəsi düzgün formatda deyil. Nümunə: +994501234567, 0501234567"
        )
        return value
