from django.urls import path

from .views import ReservePostListCreateAPIView, ReservePostMediaCreateView, ReservePostUpdateAPIView, ReservePostMediaDeleteView

urlpatterns = [
    path('', ReservePostListCreateAPIView.as_view(), name='reserve-post-list'),
    # path('social-medias/', SocialMediaPlatformListAPIView.as_view(), name='social-media-platform-list'),
    # path('platform-content-types/', PlatformContentTypesView.as_view(), name='platform-content-types'),
    path('media/', ReservePostMediaCreateView.as_view(), name='reserve-post-media-create'),
    path('media/<int:pk>/', ReservePostMediaDeleteView.as_view(), name='reserve-post-media-delete'),
    path('<int:pk>/', ReservePostUpdateAPIView.as_view(), name='reserve-post-update'),
]
