from django.urls import path, include

from . import views

urlpatterns = [
    path('hero/', views.HeroSectionAPIView.as_view(), name = 'hero-api-view' ),
    path('contact/', views.ContactSectionAPIView.as_view(), name = 'home-contact-api-view' ),
    path('expert-section/', views.ExpertsSectionAPIView.as_view(), name = 'home-expert-api-view' ),
    path('partners/', views.PartnerSectionAPIView.as_view(), name = 'partners-api-view' ),
    path('how-to-work/', views.HowToWorkSectionAPIView.as_view(), name = 'how-to-work-api-view'),
    path('freelancer-categories/', views.FreelancerCategorySectionAPIView.as_view(), name = 'freelancer-categories-api-view'),
    path('statistic/', views.StatisticsSectionAPIView.as_view(), name = 'statistic-categories-api-view'),
    path('customer-comments/', views.CustomerCommentsSectionAPIView.as_view(), name = 'customer-comments-api-view'),
]
