"""
Service layer for Package Search and AI Suggestion System
"""
import logging
import json
from typing import List, Dict, Optional, Tuple
from django.db.models import QuerySet, Q
from django.contrib.auth import get_user_model
from django.conf import settings
import google.generativeai as genai

from apps.package.models import Package, PackageCategory, PackageRequirement

User = get_user_model()
logger = logging.getLogger('api.package')
ai_logger = logging.getLogger('api.package.ai')


class SearchService:
    """Service for package search and filtering"""
    
    @staticmethod
    def search_packages(
        query: Optional[str] = None,
        filters: Optional[Dict] = None
    ) -> QuerySet:
        """
        Search packages with query and filters
        
        Args:
            query: Search text for package name and description
            filters: Dict containing category, price_min, price_max, duration_min, duration_max
            
        Returns:
            QuerySet of Package objects
        """
        filters = filters or {}
        
        # Start with optimized base queryset
        packages = SearchService.optimize_query(Package.objects.all())
        
        # Apply text search
        if query:
            packages = packages.filter(
                Q(name__icontains=query) |
                Q(description__icontains=query)
            )
            try:
                logger.info(f"Search query applied: {query}")
            except:
                logger.info("Search query applied")
        
        # Apply filters
        packages = SearchService.apply_filters(packages, filters)
        
        return packages
    
    @staticmethod
    def apply_filters(queryset: QuerySet, filters: Dict) -> QuerySet:
        """
        Apply category, price, and duration filters
        
        Args:
            queryset: Base QuerySet to filter
            filters: Dict with filter parameters
            
        Returns:
            Filtered QuerySet
        """
        # Category filter
        category_name = filters.get('category')
        if category_name:
            queryset = queryset.filter(category__name__iexact=category_name)
            try:
                logger.info(f"Category filter applied: {category_name}")
            except:
                logger.info("Category filter applied")
        
        # Price range filter
        price_min = filters.get('price_min')
        price_max = filters.get('price_max')
        if price_min is not None and price_max is not None:
            queryset = queryset.filter(
                Q(price__isnull=False, price__gte=price_min, price__lte=price_max) |
                Q(price_min__lte=price_max, price_max__gte=price_min)
            )
            logger.info(f"Price filter applied: {price_min}-{price_max}")
        
        # Duration filter
        duration_min = filters.get('duration_min')
        duration_max = filters.get('duration_max')
        if duration_min is not None and duration_max is not None:
            queryset = queryset.filter(
                period__gte=duration_min,
                period__lte=duration_max
            )
            logger.info(f"Duration filter applied: {duration_min}-{duration_max}")
        
        return queryset
    
    @staticmethod
    def optimize_query(queryset: QuerySet) -> QuerySet:
        """
        Optimize queryset with select_related and prefetch_related
        
        Args:
            queryset: Base QuerySet
            
        Returns:
            Optimized QuerySet
        """
        return queryset.select_related(
            'category'
        ).prefetch_related(
            'package_freelancer_professions__freelancer_profession',
            'package_requirements',
            'package_portfolios'
        ).only(
            'id', 'name', 'slug', 'description', 'price',
            'price_min', 'price_max', 'period', 'category'
        )


class AIService:
    """Service for AI-powered package suggestions"""
    
    def __init__(self):
        """Initialize Gemini API"""
        self.api_key = settings.GEMINI_API_KEY
        if not self.api_key or self.api_key == "YOUR_GEMINI_API_KEY_HERE":
            ai_logger.warning("GEMINI_API_KEY not configured properly")
        else:
            try:
                genai.configure(api_key=self.api_key)
                ai_logger.info("Gemini API configured successfully")
            except Exception as e:
                ai_logger.error(f"Gemini API configuration error: {e}")
    
    def generate_suggestions(
        self,
        query: str,
        category: Optional[str] = None,
        price_range: Optional[Tuple[float, float]] = None,
        duration_range: Optional[Tuple[int, int]] = None
    ) -> List[Dict]:
        """
        Generate AI-powered package suggestions based on real freelancer data
        
        Args:
            query: User search query
            category: Category name
            price_range: (min, max) price tuple
            duration_range: (min, max) duration tuple
            
        Returns:
            List of AI-generated package dictionaries or empty list if no matching freelancers
        """
        try:
            # Get freelancer data matching criteria
            freelancer_data = self._get_matching_freelancers(query, category, price_range, duration_range)
            
            # If no matching freelancers BUT category matched, still generate packages
            if not freelancer_data['has_freelancers']:
                if freelancer_data.get('category_matched'):
                    # Kateqoriya uyğundur, amma freelancer yoxdur
                    # Kateqoriya məlumatına əsasən paket yarat
                    try:
                        ai_logger.info(f"No freelancers but category matched, generating packages")
                    except:
                        pass
                    # Continue to generate packages based on category
                else:
                    # Nə freelancer, nə də kateqoriya uyğun deyil
                    try:
                        ai_logger.info(f"No freelancers and no category match")
                    except:
                        pass
                    return []
            
            # Build context with real freelancer data
            context = self._build_context_with_freelancers(
                query, category, price_range, duration_range, freelancer_data
            )
            
            # Build prompt
            prompt = self._build_prompt(context)
            
            # Call Gemini API
            model = genai.GenerativeModel('gemini-2.5-flash')
            response = model.generate_content(prompt)
            
            # Parse response and add freelancer data
            suggestions = self._parse_ai_response(response.text, freelancer_data)
            
            try:
                ai_logger.info(f"AI suggestions generated successfully")
            except:
                pass
            return suggestions
            
        except Exception as e:
            ai_logger.error(f"AI generation failed: {e}", exc_info=True)
            # Return empty list instead of fallback if no matching freelancers
            freelancer_data = self._get_matching_freelancers(query, category, price_range, duration_range)
            if not freelancer_data['has_freelancers']:
                return []
            return self._fallback_suggestions(query, category, price_range, duration_range, freelancer_data)
    
    def _get_matching_freelancers(
        self,
        query: str,
        category: Optional[str],
        price_range: Optional[Tuple[float, float]],
        duration_range: Optional[Tuple[int, int]]
    ) -> Dict:
        """Get freelancers matching the search criteria including category info"""
        from django.db.models import Q, Avg, Count
        from apps.user.models import Profile, ProfileSalaryType
        from apps.freelancer.models import FreelancerCategory
        
        # Start with freelancers
        freelancers = Profile.objects.filter(is_freelancer=True)
        
        # Check if query matches any FreelancerCategory description
        matching_categories = []
        category_info = None
        category_matched = False
        
        if query:
            # Əgər category parametri verilmişsə, yalnız o kateqoriyada axtar
            if category:
                matching_categories = FreelancerCategory.objects.filter(
                    Q(name__iexact=category) | Q(slug__iexact=category)
                ).filter(
                    Q(large_description__icontains=query)
                )
            else:
                # Kateqoriya verilməyibsə, bütün kateqoriyalarda axtar
                matching_categories = FreelancerCategory.objects.filter(
                    Q(large_description__icontains=query)
                )
            
            if matching_categories.exists():
                category_info = matching_categories.first()
                category_matched = True
                
                # Kateqoriya məlumatından açar sözlər çıxart
                # Məsələn: "telegram chatbotu" axtarışı → "telegram", "chatbot", "bot" açar sözləri
                query_words = query.lower().split()
                category_keywords = []
                
                # Kateqoriya məlumatından oxşar sözlər tap
                category_text = f"{category_info.small_description} {category_info.large_description}".lower()
                
                for word in query_words:
                    if len(word) > 3:  # 3+ hərfli sözlər
                        # Əgər kateqoriya məlumatında bu söz varsa
                        if word in category_text:
                            category_keywords.append(word)
                        # Və ya oxşar sözlər tap (məsələn: "telegram" → "telegram bot")
                        for cat_word in category_text.split():
                            if len(cat_word) > 3 and (word in cat_word or cat_word in word):
                                category_keywords.append(cat_word)
                
                # Unikal açar sözlər
                category_keywords = list(set(category_keywords))
                
                # Freelancer-ləri bu açar sözlərə görə tap
                q_filter = Q()
                for keyword in category_keywords[:15]:  # İlk 15 açar söz
                    q_filter |= Q(profile_professions__profession__name__icontains=keyword) | \
                               Q(skills__name__icontains=keyword) | \
                               Q(description__icontains=keyword)
                
                if q_filter:
                    freelancers = freelancers.filter(q_filter).distinct()
                else:
                    # Əgər açar söz tapılmadısa, adi axtarış
                    freelancers = freelancers.filter(
                        Q(profile_professions__profession__name__icontains=query) |
                        Q(skills__name__icontains=query) |
                        Q(description__icontains=query)
                    ).distinct()
            else:
                # Kateqoriyada tapılmadı, adi axtarış
                freelancers = freelancers.filter(
                    Q(profile_professions__profession__name__icontains=query) |
                    Q(skills__name__icontains=query) |
                    Q(description__icontains=query)
                ).distinct()
        
        # Filter by price range if specified
        if price_range:
            price_min, price_max = price_range
            freelancers = freelancers.filter(
                salaries__amount__gte=price_min,
                salaries__amount__lte=price_max
            ).distinct()
        
        # Get freelancer count
        freelancer_count = freelancers.count()
        
        if freelancer_count == 0:
            return {
                'has_freelancers': False,
                'count': 0,
                'professions': [],
                'skills': [],
                'avg_price': 0,
                'price_range': (0, 0),
                'avg_rating': 0,
                'category_matched': category_matched,
                'category_info': {
                    'name': category_info.name if category_info else None,
                    'description': category_info.small_description if category_info else None,
                    'full_description': category_info.large_description if category_info else None
                } if category_info else None
            }
        
        # Get professions
        professions = list(
            freelancers.values_list('profile_professions__profession__name', flat=True)
            .distinct()[:10]
        )
        professions = [p for p in professions if p]
        
        # Get skills
        skills = list(
            freelancers.values_list('skills__name', flat=True)
            .distinct()[:15]
        )
        skills = [s for s in skills if s]
        
        # Get price statistics
        salary_stats = ProfileSalaryType.objects.filter(
            profile__in=freelancers
        ).aggregate(
            avg_price=Avg('amount'),
            min_price=Avg('amount'),
            max_price=Avg('amount')
        )
        
        avg_price = salary_stats.get('avg_price') or 250
        
        # Get rating
        avg_rating = freelancers.filter(
            rating__isnull=False
        ).aggregate(avg_rating=Avg('rating')).get('avg_rating') or 4.5
        
        return {
            'has_freelancers': True,
            'count': freelancer_count,
            'professions': professions,
            'skills': skills,
            'avg_price': round(avg_price, 2),
            'price_range': (price_range[0], price_range[1]) if price_range else (50, 500),
            'avg_rating': round(avg_rating, 1),
            'category_matched': category_matched,
            'category_info': {
                'name': category_info.name if category_info else None,
                'description': category_info.small_description if category_info else None,
                'full_description': category_info.large_description if category_info else None
            } if category_info else None
        }
    
    def _build_context_with_freelancers(
        self,
        query: str,
        category: Optional[str],
        price_range: Optional[Tuple[float, float]],
        duration_range: Optional[Tuple[int, int]],
        freelancer_data: Dict
    ) -> Dict:
        """Build context dictionary for AI prompt with real freelancer data"""
        # Get category info if available
        category_context = ""
        if freelancer_data.get('category_info'):
            cat_info = freelancer_data['category_info']
            category_context = f"\nKateqoriya: {cat_info['name']}\nKateqoriya haqqında: {cat_info['description']}\nƏtraflı: {cat_info['full_description'][:200]}..."
        
        # Əgər freelancer yoxdursa amma kateqoriya uyğundursa
        if freelancer_data['count'] == 0 and freelancer_data.get('category_matched'):
            context = {
                "query": query or "xidmət",
                "category": category or "ümumi",
                "price": f"{price_range[0]}-{price_range[1]} AZN" if price_range else "250-500 AZN",
                "duration": f"{duration_range[0]}-{duration_range[1]} gün" if duration_range else "5-10 gün",
                "freelancer_count": 0,
                "professions": "kateqoriyaya uyğun",
                "skills": "kateqoriya məlumatına əsasən",
                "avg_price": 350,
                "avg_rating": 4.5,
                "category_context": category_context,
                "category_based": True
            }
        else:
            context = {
                "query": query or "xidmət",
                "category": category or "ümumi",
                "price": f"{price_range[0]}-{price_range[1]} AZN" if price_range else f"orta {freelancer_data['avg_price']} AZN",
                "duration": f"{duration_range[0]}-{duration_range[1]} gün" if duration_range else "müxtəlif müddət",
                "freelancer_count": freelancer_data['count'],
                "professions": ", ".join(freelancer_data['professions'][:5]) if freelancer_data['professions'] else "müxtəlif",
                "skills": ", ".join(freelancer_data['skills'][:10]) if freelancer_data['skills'] else "müxtəlif bacarıqlar",
                "avg_price": freelancer_data['avg_price'],
                "avg_rating": freelancer_data['avg_rating'],
                "category_context": category_context,
                "category_based": False
            }
        
        return context
    
    def _build_prompt(self, context: Dict) -> str:
        """Build AI prompt from context with real freelancer data"""
        
        if context.get('category_based'):
            # Kateqoriya əsaslı paket generasiyası
            prompt = f"""
İstifadəçi axtarır: "{context['query']}"
{context['category_context']}

ÖNƏMLİ: 
Bu axtarış kateqoriya məlumatına uyğundur, amma hal-hazırda bu xidməti təklif edən freelancer yoxdur.
Kateqoriya məlumatına əsasən potensial paketlər yarat.

JSON formatında 3 paket təklifi yarat:
[
    {{
        "name": "paket adı (kateqoriya məlumatına uyğun)",
        "description": "ətraflı təsvir - kateqoriya kontekstinə uyğun xidmət təsviri (minimum 80 simvol)",
        "price": number (təxmini qiymət: 250-500 AZN aralığında),
        "period": number (gün, 5-15 arası),
        "category": "{context['category']}"
    }}
]

Yalnız JSON formatında cavab ver, əlavə mətn yazma.
"""
        else:
            # Normal freelancer əsaslı paket generasiyası
            prompt = f"""
İstifadəçi axtarır: "{context['query']}"
Kateqoriya: {context['category']}
Qiymət aralığı: {context['price']}
Müddət: {context['duration']}
{context['category_context']}

REAL FREELANCER MƏLUMATLARI:
- Uyğun freelancer sayı: {context['freelancer_count']}
- Peşələr: {context['professions']}
- Bacarıqlar: {context['skills']}
- Orta qiymət: {context['avg_price']} AZN
- Orta reytinq: {context['avg_rating']}

ÖNƏMLİ: 
1. Yalnız mövcud freelancer-lərin bacarıqlarına və qiymət aralığına uyğun paketlər yarat!
2. Əgər kateqoriya məlumatı varsa, paket təsvirində kateqoriya kontekstini nəzərə al!

JSON formatında 3 paket təklifi yarat:
[
    {{
        "name": "paket adı (freelancer-lərin bacarıqlarına və kateqoriyaya uyğun)",
        "description": "ətraflı təsvir - freelancer-lərin hansı bacarıqlarını istifadə edəcəyini və kateqoriya kontekstini qeyd et (minimum 80 simvol)",
        "price": number (orta qiymətə yaxın olmalıdır: {context['avg_price']}),
        "period": number (gün),
        "category": "{context['category']}"
    }}
]

Qiymətlər real freelancer qiymətlərinə uyğun olmalıdır!
Yalnız JSON formatında cavab ver, əlavə mətn yazma.
"""
        
        return prompt
    
    def _parse_ai_response(self, response_text: str, freelancer_data: Dict) -> List[Dict]:
        """Parse AI response and format as package dictionaries with real freelancer data"""
        # Clean response
        text = response_text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
        
        # Parse JSON
        suggestions = json.loads(text)
        
        # Format as package dictionaries with real freelancer data
        ai_packages = []
        for i, item in enumerate(suggestions[:3]):
            ai_packages.append({
                "id": f"ai_{i+1}",
                "name": item.get("name", "AI Təklifi"),
                "description": item.get("description", "AI tərəfindən generasiya edilmiş paket"),
                "price": item.get("price", freelancer_data['avg_price']),
                "price_range": None,
                "period": item.get("period", 5),
                "rating": freelancer_data['avg_rating'],
                "freelancer_count": freelancer_data['count'],
                "slug": None,
                "package_freelancer_professions": [],
                "is_ai_suggested": True
            })
        
        return ai_packages
    
    def _fallback_suggestions(
        self,
        query: str,
        category: Optional[str],
        price_range: Optional[Tuple[float, float]],
        duration_range: Optional[Tuple[int, int]],
        freelancer_data: Dict
    ) -> List[Dict]:
        """Generate fallback suggestions based on real freelancer data"""
        # Use real freelancer data
        base_price = freelancer_data['avg_price']
        
        if duration_range:
            base_period = (duration_range[0] + duration_range[1]) / 2
        else:
            base_period = 5
        
        category_name = category or "Xidmət"
        
        try:
            ai_logger.info(f"Using fallback suggestions with real freelancer data")
        except:
            pass
        
        # Get profession names for description
        professions_text = ", ".join(freelancer_data['professions'][:3]) if freelancer_data['professions'] else "müxtəlif sahələr"
        skills_text = ", ".join(freelancer_data['skills'][:5]) if freelancer_data['skills'] else "müxtəlif bacarıqlar"
        
        return [
            {
                "id": "ai_1",
                "name": f"{query} - Professional",
                "description": f"Professional xidmət. Bacarıqlar: {skills_text}. {freelancer_data['count']} freelancer mövcuddur.",
                "price": base_price,
                "price_range": None,
                "period": int(base_period),
                "rating": freelancer_data['avg_rating'],
                "freelancer_count": freelancer_data['count'],
                "slug": None,
                "package_freelancer_professions": [],
                "is_ai_suggested": True
            },
            {
                "id": "ai_2",
                "name": f"{category_name} - Premium",
                "description": f"Premium xidmət {professions_text} sahəsində. Əlavə dəstək və keyfiyyət.",
                "price": int(base_price * 1.3),
                "price_range": None,
                "period": int(base_period + 2),
                "rating": freelancer_data['avg_rating'],
                "freelancer_count": max(1, int(freelancer_data['count'] * 0.7)),
                "slug": None,
                "package_freelancer_professions": [],
                "is_ai_suggested": True
            },
            {
                "id": "ai_3",
                "name": f"{query} - Başlanğıc",
                "description": f"Büdcəyə uyğun başlanğıc paketi. Əsas bacarıqlar: {skills_text[:50]}...",
                "price": int(base_price * 0.7),
                "price_range": None,
                "period": max(2, int(base_period - 1)),
                "rating": freelancer_data['avg_rating'],
                "freelancer_count": freelancer_data['count'],
                "slug": None,
                "package_freelancer_professions": [],
                "is_ai_suggested": True
            }
        ]


class DetailService:
    """Service for package detail operations"""
    
    @staticmethod
    def get_package_detail(slug: str) -> Dict:
        """
        Get detailed package information
        
        Args:
            slug: Package slug
            
        Returns:
            Dictionary with package details
            
        Raises:
            Package.DoesNotExist: If package not found
        """
        package = Package.objects.select_related('category').prefetch_related(
            'package_freelancer_professions__freelancer_profession',
            'package_requirements',
            'package_portfolios'
        ).get(slug=slug)
        
        # Get related freelancers
        freelancers = DetailService.get_related_freelancers(package, limit=5)
        
        # Format price display
        display_price = DetailService.format_price_display(package)
        
        # Get similar packages
        similar_packages = DetailService.get_similar_packages(package, limit=3)
        
        # Extract features from requirements (first 4)
        features = [r.requirement for r in package.package_requirements.all()[:4]]
        
        detail = {
            "id": package.id,
            "name": package.name,
            "slug": package.slug,
            "description": package.description or "",
            "price": display_price,
            "price_range": f"{package.price_min}-{package.price_max}" if package.price_min and package.price_max else None,
            "period": package.period,
            "rating": 4.5,  # Can be enhanced with real rating system
            "freelancer_count": len(freelancers),
            "category": package.category.name if package.category else "Ümumi",
            "package_freelancer_professions": [
                {
                    "id": pfp.id,
                    "freelancer_profession": {
                        "id": pfp.freelancer_profession.id,
                        "name": pfp.freelancer_profession.name
                    },
                    "freelancer_count": User.objects.filter(
                        user_profile__professions=pfp.freelancer_profession
                    ).distinct().count(),
                    "average_rating": 4.5  # Can be calculated from real data
                }
                for pfp in package.package_freelancer_professions.all()
            ],
            "package_requirements": [
                {"id": r.id, "requirement": r.requirement}
                for r in package.package_requirements.all()
            ],
            "package_portfolios": [
                {"id": p.id, "image": p.cover_image.url if p.cover_image else None}
                for p in package.package_portfolios.all()
            ],
            "features": features,
            "freelancers": freelancers,
            "reviews": [],  # TODO: Implement review system
            "similar_packages": similar_packages,
            "is_ai_suggested": False
        }
        
        try:
            logger.info(f"Package detail retrieved: {slug}")
        except:
            logger.info("Package detail retrieved")
        return detail
    
    @staticmethod
    def get_related_freelancers(package: Package, limit: int = 5) -> List[Dict]:
        """
        Get freelancers related to package professions
        
        Args:
            package: Package instance
            limit: Maximum number of freelancers
            
        Returns:
            List of freelancer dictionaries
        """
        # Get required professions
        required_professions = package.package_freelancer_professions.values_list(
            'freelancer_profession',
            flat=True
        )
        
        # Find freelancers with those professions
        freelancers = User.objects.filter(
            user_profile__professions__in=required_professions
        ).distinct()[:limit]
        
        freelancer_data = []
        for freelancer in freelancers:
            freelancer_data.append({
                "id": freelancer.id,
                "name": freelancer.get_full_name() or freelancer.username,
                "rating": getattr(freelancer, 'rating', 0) or 0,
                "completed_jobs": getattr(freelancer, 'completed_jobs', 0) or 0,
                "profession": (
                    freelancer.user_profile.professions.first().name
                    if hasattr(freelancer, 'user_profile') and freelancer.user_profile.professions.exists()
                    else "Frilanser"
                )
            })
        
        return freelancer_data
    
    @staticmethod
    def format_price_display(package: Package) -> str:
        """
        Format price for display
        
        Args:
            package: Package instance
            
        Returns:
            Formatted price string or float
        """
        if package.price:
            return package.price
        elif package.price_min and package.price_max:
            return f"{package.price_min}-{package.price_max}"
        else:
            return "Büdcəyə uyğun"
    
    @staticmethod
    def get_similar_packages(package: Package, limit: int = 3) -> List[Dict]:
        """
        Get similar packages based on category and professions
        
        Args:
            package: Current package
            limit: Maximum number of similar packages
            
        Returns:
            List of similar package dictionaries
        """
        # Find packages in same category or with similar professions
        similar = Package.objects.filter(
            category=package.category
        ).exclude(
            id=package.id
        ).select_related('category')[:limit]
        
        similar_list = []
        for pkg in similar:
            similar_list.append({
                "id": pkg.id,
                "name": pkg.name,
                "slug": pkg.slug,
                "price": pkg.price or (pkg.price_min + pkg.price_max) / 2 if pkg.price_min and pkg.price_max else 0,
                "rating": 4.5
            })
        
        return similar_list
