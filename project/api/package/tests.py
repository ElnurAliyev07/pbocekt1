"""
Tests for Package Search and AI Suggestion System
"""
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from unittest.mock import patch, MagicMock

from apps.package.models import Package, PackageCategory, PackageFreelancerProfession
from apps.freelancer.models import FreelancerProfession
from .services import SearchService, AIService, DetailService

User = get_user_model()


class SearchServiceTestCase(TestCase):
    """Unit tests for SearchService"""
    
    def setUp(self):
        """Set up test data"""
        self.category = PackageCategory.objects.create(name="Dizayn")
        self.package1 = Package.objects.create(
            name="Logo Dizayn",
            slug="logo-dizayn",
            description="Professional logo dizayn xidməti",
            price=200,
            period=5,
            category=self.category
        )
        self.package2 = Package.objects.create(
            name="Veb Dizayn",
            slug="veb-dizayn",
            description="Responsive veb sayt dizaynı",
            price_min=300,
            price_max=500,
            period=10,
            category=self.category
        )
    
    def test_search_by_query(self):
        """Test search with query parameter"""
        results = SearchService.search_packages(query="logo")
        self.assertEqual(results.count(), 1)
        self.assertEqual(results.first().name, "Logo Dizayn")
    
    def test_filter_by_price_range(self):
        """Test filtering by price range"""
        filters = {'price_min': 150, 'price_max': 250}
        results = SearchService.search_packages(filters=filters)
        self.assertEqual(results.count(), 1)
        self.assertEqual(results.first().name, "Logo Dizayn")
    
    def test_filter_by_duration(self):
        """Test filtering by duration"""
        filters = {'duration_min': 1, 'duration_max': 7}
        results = SearchService.search_packages(filters=filters)
        self.assertEqual(results.count(), 1)
        self.assertEqual(results.first().period, 5)
    
    def test_optimize_query_performance(self):
        """Test query optimization"""
        queryset = Package.objects.all()
        optimized = SearchService.optimize_query(queryset)
        # Check that select_related and prefetch_related are applied
        self.assertIn('category', str(optimized.query))


class AIServiceTestCase(TestCase):
    """Unit tests for AIService"""
    
    def setUp(self):
        """Set up AI service"""
        self.ai_service = AIService()
    
    @patch('google.generativeai.GenerativeModel')
    def test_generate_suggestions_success(self, mock_model):
        """Test successful AI suggestion generation"""
        # Mock AI response
        mock_response = MagicMock()
        mock_response.text = '''[
            {"name": "Test Paket", "description": "Test təsvir", "price": 100, "period": 5}
        ]'''
        mock_model.return_value.generate_content.return_value = mock_response
        
        suggestions = self.ai_service.generate_suggestions(
            query="test",
            price_range=(50, 200),
            duration_range=(3, 7)
        )
        
        self.assertEqual(len(suggestions), 1)
        self.assertTrue(suggestions[0]['is_ai_suggested'])
    
    def test_fallback_on_ai_failure(self):
        """Test fallback when AI fails"""
        suggestions = self.ai_service._fallback_suggestions(
            query="test",
            category="Dizayn",
            price_range=(100, 300),
            duration_range=(3, 7)
        )
        
        self.assertEqual(len(suggestions), 3)
        self.assertTrue(all(s['is_ai_suggested'] for s in suggestions))
    
    def test_prompt_building(self):
        """Test AI prompt construction"""
        context = {
            'query': 'logo',
            'category': 'Dizayn',
            'price': '100-200 AZN',
            'duration': '3-7 gün',
            'popular_categories': 'Dizayn, Proqramlaşdırma',
            'common_requirements': 'Sürətli, Keyfiyyətli'
        }
        prompt = self.ai_service._build_prompt(context)
        
        self.assertIn('logo', prompt)
        self.assertIn('Dizayn', prompt)
        self.assertIn('JSON', prompt)


class DetailServiceTestCase(TestCase):
    """Unit tests for DetailService"""
    
    def setUp(self):
        """Set up test data"""
        self.category = PackageCategory.objects.create(name="Dizayn")
        self.package = Package.objects.create(
            name="Logo Dizayn",
            slug="logo-dizayn",
            description="Professional logo dizayn",
            price=200,
            period=5,
            category=self.category
        )
    
    def test_get_package_detail(self):
        """Test getting package details"""
        detail = DetailService.get_package_detail("logo-dizayn")
        
        self.assertEqual(detail['name'], "Logo Dizayn")
        self.assertEqual(detail['price'], 200)
        self.assertFalse(detail['is_ai_suggested'])
    
    def test_format_price_display(self):
        """Test price formatting"""
        # Test with fixed price
        price = DetailService.format_price_display(self.package)
        self.assertEqual(price, 200)
        
        # Test with price range
        package_range = Package.objects.create(
            name="Test",
            slug="test",
            price_min=100,
            price_max=300,
            period=5
        )
        price = DetailService.format_price_display(package_range)
        self.assertEqual(price, "100-300")


class PackageSearchAPITestCase(APITestCase):
    """Integration tests for Package Search API"""
    
    def setUp(self):
        """Set up test client and data"""
        self.client = APIClient()
        self.url = '/api/packages/search/'
        
        self.category = PackageCategory.objects.create(name="Dizayn")
        self.package = Package.objects.create(
            name="Logo Dizayn",
            slug="logo-dizayn",
            description="Professional logo dizayn xidməti",
            price=200,
            period=5,
            category=self.category
        )
    
    def test_search_with_results(self):
        """Test search that returns results"""
        data = {'query': 'logo', 'page': 1, 'page_size': 6}
        response = self.client.post(self.url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        self.assertFalse(response.data['ai_generated'])
        self.assertEqual(len(response.data['results']), 1)
    
    @patch('api.package.services.AIService.generate_suggestions')
    def test_search_without_results_triggers_ai(self, mock_ai):
        """Test that no results triggers AI suggestions"""
        mock_ai.return_value = [
            {
                'id': 'ai_1',
                'name': 'AI Təklifi',
                'is_ai_suggested': True
            }
        ]
        
        data = {'query': 'nonexistent', 'page': 1, 'page_size': 6}
        response = self.client.post(self.url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['ai_generated'])
        mock_ai.assert_called_once()
    
    def test_detail_view(self):
        """Test detail view"""
        data = {'detail_slug': 'logo-dizayn'}
        response = self.client.post(self.url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('detail', response.data)
        self.assertEqual(response.data['detail']['name'], 'Logo Dizayn')
    
    def test_pagination(self):
        """Test pagination"""
        # Create multiple packages
        for i in range(10):
            Package.objects.create(
                name=f"Paket {i}",
                slug=f"paket-{i}",
                price=100,
                period=5
            )
        
        data = {'page': 1, 'page_size': 5}
        response = self.client.post(self.url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 5)
        self.assertGreater(response.data['count'], 5)
    
    @patch('api.package.services.AIService.generate_suggestions')
    def test_ai_suggest_parameter(self, mock_ai):
        """Test ai_suggest parameter"""
        mock_ai.return_value = [{'id': 'ai_1', 'is_ai_suggested': True}]
        
        data = {'query': 'test', 'ai_suggest': True}
        response = self.client.post(self.url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['ai_generated'])
        mock_ai.assert_called_once()
    
    def test_validation_error(self):
        """Test validation errors"""
        data = {'price_min': 500, 'price_max': 100}  # Invalid range
        response = self.client.post(self.url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)


class PerformanceTestCase(TestCase):
    """Performance tests"""
    
    def setUp(self):
        """Set up test data"""
        category = PackageCategory.objects.create(name="Test")
        for i in range(20):
            Package.objects.create(
                name=f"Package {i}",
                slug=f"package-{i}",
                price=100 + i * 10,
                period=5,
                category=category
            )
    
    def test_search_query_count(self):
        """Test that search uses minimal queries"""
        from django.test.utils import override_settings
        from django.db import connection
        from django.test.utils import CaptureQueriesContext
        
        with CaptureQueriesContext(connection) as context:
            results = SearchService.search_packages(query="Package")
            list(results[:10])  # Force evaluation
        
        # Should use max 3-4 queries (base query + related data)
        self.assertLessEqual(len(context.captured_queries), 5)
