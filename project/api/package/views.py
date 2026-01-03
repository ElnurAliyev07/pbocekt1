import logging
from django.contrib.auth import get_user_model
from rest_framework.generics import ListAPIView, RetrieveAPIView, ListCreateAPIView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, filters
from rest_framework.exceptions import ValidationError
from drf_spectacular.utils import extend_schema, OpenApiExample
from django_filters.rest_framework import DjangoFilterBackend

from apps.package.models import Package, Portfolio
from utils.api.pagination.page_number_pagination import CustomPageNumberPagination

from .serializers import (
    PackageSerializer,
    PortfolioSerializer,
    PackageSearchSerializer,
    PackageDetailSerializer,
    SearchRequestSerializer,
    AIInterestSerializer
)
from .services import SearchService, AIService, DetailService
from .utils import ErrorResponse, AIServiceException

User = get_user_model()
logger = logging.getLogger('api.package')
ai_logger = logging.getLogger('api.package.ai')


@extend_schema(tags=['Packages'])
class PackageListAPIView(ListCreateAPIView):
    """List all packages"""
    queryset = Package.objects.all()
    serializer_class = PackageSerializer
    search_fields = ["name", ]
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    pagination_class = CustomPageNumberPagination


@extend_schema(tags=['Packages'])
class PackageDetailAPIView(RetrieveAPIView):
    """Get package detail by slug"""
    queryset = Package.objects.all()
    serializer_class = PackageSerializer
    lookup_field = 'slug'


@extend_schema(tags=['Packages'])
class PackagePortfolioListAPIView(ListAPIView):
    """List portfolios for a package"""
    serializer_class = PortfolioSerializer
    pagination_class = CustomPageNumberPagination

    def get_queryset(self):
        slug = self.kwargs.get('slug')
        return Portfolio.objects.filter(package__slug=slug)



@extend_schema(
    tags=['Packages'],
    summary="Paket axtarışı, detallar və AI təklifləri",
    description="""
    Bu endpoint paket axtarışı, AI təklifləri və detail məlumatları təmin edir.
    
    **Axtarış**: query, category, price və duration filterləri ilə
    **AI Təklifləri**: Nəticə tapılmadıqda avtomatik və ya ai_suggest=true ilə
    **Detail**: detail_slug parametri ilə tək paket məlumatları
    
    ### Parametrlər:
    - `query`: Axtarış mətni (paket adı və təsvirində)
    - `category`: Kateqoriya adı
    - `price_min`, `price_max`: Qiymət aralığı
    - `duration_min`, `duration_max`: Müddət aralığı (gün)
    - `page`, `page_size`: Pagination
    - `detail_slug`: Tək paket detalları üçün
    - `ai_suggest`: Birbaşa AI təklifləri (true/false)
    """,
    request=SearchRequestSerializer,
    examples=[
        OpenApiExample(
            'Search Example',
            value={
                'query': 'logo dizayn',
                'category': 'Dizayn',
                'price_min': 50,
                'price_max': 300,
                'page': 1,
                'page_size': 6
            },
            description='Normal axtarış sorğusu',
            request_only=True
        ),
        OpenApiExample(
            'Detail Example',
            value={'detail_slug': 'logo-dizayn-paketi'},
            description='Tək paket detalları',
            request_only=True
        ),
        OpenApiExample(
            'AI Suggest Example',
            value={
                'query': 'veb sayt',
                'ai_suggest': True
            },
            description='Birbaşa AI təklifləri',
            request_only=True
        )
    ],
    responses={
        200: {'description': 'Uğurlu cavab'},
        404: {'description': 'Paket tapılmadı'},
        500: {'description': 'Server xətası'}
    }
)
class PackageSearchAPIView(APIView):
    """Enhanced package search with AI suggestions"""
    
    def post(self, request):
        """Handle package search, detail, and AI suggestion requests"""
        try:
            # Validate input
            validated_data = self._validate_input(request.data)
            
            # Process request
            result = self._process_request(validated_data)
            
            return Response(result)
            
        except ValidationError as e:
            logger.warning(f"Validation error: {e.detail}")
            return ErrorResponse.validation_error(e.detail)
            
        except Package.DoesNotExist:
            try:
                logger.info(f"Package not found: {request.data.get('detail_slug')}")
            except:
                logger.info("Package not found")
            return ErrorResponse.not_found()
            
        except AIServiceException as e:
            logger.error(f"AI service error: {e}")
            return self._handle_ai_fallback(validated_data)
            
        except Exception as e:
            logger.error(f"Unexpected error: {e}", exc_info=True)
            return ErrorResponse.server_error()
    
    def _validate_input(self, data: dict) -> dict:
        """Validate request input"""
        serializer = SearchRequestSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        return serializer.validated_data
    
    def _process_request(self, data: dict) -> dict:
        """Process the request based on parameters"""
        # Check for detail request
        detail_slug = data.get('detail_slug')
        if detail_slug:
            return self._handle_detail_request(detail_slug)
        
        # Check for AI suggest request
        ai_suggest = data.get('ai_suggest', False)
        if ai_suggest:
            return self._handle_ai_suggest_request(data)
        
        # Normal search request
        return self._handle_search_request(data)
    
    def _handle_detail_request(self, slug: str) -> dict:
        """Handle detail view request"""
        detail = DetailService.get_package_detail(slug)
        return {"detail": detail}
    
    def _handle_ai_suggest_request(self, data: dict) -> dict:
        """Handle AI suggestion request"""
        query = data.get('query', '')
        category = data.get('category')
        
        price_range = None
        if data.get('price_min') is not None and data.get('price_max') is not None:
            price_range = (data['price_min'], data['price_max'])
        
        duration_range = None
        if data.get('duration_min') is not None and data.get('duration_max') is not None:
            duration_range = (data['duration_min'], data['duration_max'])
        
        ai_service = AIService()
        suggestions = ai_service.generate_suggestions(
            query=query,
            category=category,
            price_range=price_range,
            duration_range=duration_range
        )
        
        return {
            "results": suggestions,
            "count": len(suggestions),
            "ai_generated": True,
            "message": "AI tərəfindən generasiya edilmiş təkliflər"
        }

    
    def _handle_search_request(self, data: dict) -> dict:
        """Handle normal search request"""
        query = data.get('query', '')
        filters = {
            'category': data.get('category'),
            'price_min': data.get('price_min'),
            'price_max': data.get('price_max'),
            'duration_min': data.get('duration_min'),
            'duration_max': data.get('duration_max')
        }
        
        # Search packages
        packages = SearchService.search_packages(query=query, filters=filters)
        
        # Get total count
        total_count = packages.count()
        
        # Debug log
        try:
            logger.info(f"Search: query={query}, filters={filters}, found={total_count}")
        except:
            pass
        
        # Apply pagination
        page = data.get('page', 1)
        page_size = data.get('page_size', 6)
        start = (page - 1) * page_size
        end = start + page_size
        packages = packages[start:end]
        
        # If no results and query exists, trigger AI suggestions
        if total_count == 0 and query:
            try:
                logger.info(f"No results found for query: {query}, triggering AI suggestions")
            except:
                logger.info("No results found, triggering AI suggestions")
            return self._handle_ai_suggest_request(data)
        
        # Serialize results using PackageSearchSerializer
        serializer = PackageSearchSerializer(packages, many=True)
        
        return {
            "results": serializer.data,
            "count": total_count,
            "ai_generated": False,
            "debug": {
                "query": query,
                "total_packages_in_db": packages.model.objects.count(),
                "filters_applied": filters
            }
        }
    
    def _handle_ai_fallback(self, data: dict) -> Response:
        """Handle AI service failure with fallback"""
        query = data.get('query', '')
        category = data.get('category')
        
        price_range = None
        if data.get('price_min') is not None and data.get('price_max') is not None:
            price_range = (data['price_min'], data['price_max'])
        
        duration_range = None
        if data.get('duration_min') is not None and data.get('duration_max') is not None:
            duration_range = (data['duration_min'], data['duration_max'])
        
        ai_service = AIService()
        suggestions = ai_service._fallback_suggestions(
            query=query,
            category=category,
            price_range=price_range,
            duration_range=duration_range
        )
        
        return Response({
            "results": suggestions,
            "count": len(suggestions),
            "ai_generated": True,
            "message": "Axtarışınıza uyğun nəticə tapılmadı. AI tərəfindən oxşar təkliflər göstərilir."
        })



@extend_schema(
    tags=['Packages'],
    summary="AI Paket Maraq Bildirmə",
    description="İstifadəçi AI təklif edilmiş paketə maraq göstərdikdə məlumatlarını qeydə al",
    request=AIInterestSerializer,
    responses={
        200: {
            'description': 'Uğurlu qeydiyyat',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': 'Müraciətiniz qeydə alındı. Tezliklə sizinlə əlaqə saxlanılacaq.'
                }
            }
        },
        400: {'description': 'Validation xətası'}
    }
)
class AIPackageInterestAPIView(APIView):
    """Handle AI package interest submissions"""
    
    def get(self, request):
        """Get list of package requests (for testing/admin)"""
        try:
            from apps.package.models import PackageRequest
            
            # Get all requests
            requests_list = PackageRequest.objects.all().order_by('-created_at')[:20]
            
            data = [{
                'id': req.id,
                'package_name': req.package_name,
                'contact_name': req.contact_name,
                'contact_email': req.contact_email,
                'contact_phone': req.contact_phone,
                'price': float(req.price),
                'period': req.period,
                'status': req.status,
                'created_at': req.created_at,
            } for req in requests_list]
            
            return Response({
                "success": True,
                "count": len(data),
                "results": data
            })
            
        except Exception as e:
            logger.error(f"Package Request GET error: {e}", exc_info=True)
            return ErrorResponse.server_error()
    
    def post(self, request):
        """Record user interest in AI-suggested package and create package request"""
        try:
            # Log incoming data for debugging
            try:
                logger.info(f"AI Interest POST data keys: {list(request.data.keys())}")
            except:
                pass
            
            # Validate input
            serializer = AIInterestSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            
            data = serializer.validated_data
            
            # Create PackageRequest (admin paneldə görünəcək)
            from apps.package.models import PackageRequest
            # Convert to proper types
            try:
                price = float(data.get('package_price', 250))
            except (ValueError, TypeError):
                price = 250
            
            try:
                period = int(data.get('package_period', 7))
            except (ValueError, TypeError):
                period = 7
            
            package_request = PackageRequest.objects.create(
                package_name=data['package_name'],
                description=data.get('package_description', data.get('message', 'AI tərəfindən təklif edilmiş paket')),
                price=price,
                period=period,
                contact_name=data['name'],
                contact_email=data['email'],
                contact_phone=data['phone'],
                additional_notes=data.get('message', ''),
                user=request.user if request.user.is_authenticated else None,
                status='pending'
            )
            
            # Log the request (safe encoding for unicode characters)
            try:
                logger.info(f"Package Request saved: ID={package_request.id}")
                ai_logger.info(
                    f"Package request recorded - ID: {package_request.id}, "
                    f"Email: {data['email']}, Phone: {data['phone']}"
                )
            except Exception as log_error:
                # If logging fails, continue without logging
                pass
            
            return Response({
                "success": True,
                "message": "Müraciətiniz qeydə alındı. Tezliklə sizinlə əlaqə saxlanılacaq.",
                "request_id": package_request.id
            })
            
        except ValidationError as e:
            logger.warning(f"AI Interest validation error: {e.detail}")
            return ErrorResponse.validation_error(e.detail)
            
        except Exception as e:
            logger.error(f"AI Interest error: {e}", exc_info=True)
            return ErrorResponse.server_error()
