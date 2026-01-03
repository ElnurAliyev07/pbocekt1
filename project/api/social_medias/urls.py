from django.urls import path, include

# from .views.instagram import InstagramAccountsListView, InstagramAccountDetailView, InstagramAccountMediaDetailView, InstagramAccountMediaPublishView, InstagramTestApi, InstagramCallbackView
from .views.instagram import InstagramCallbackView

urlpatterns = [
    # path('instagram/accounts/', InstagramAccountsListView.as_view(), name='instagram-accounts-list'),
    
    path('instagram/callback/', InstagramCallbackView.as_view()),

  
    # path('instagram/accounts/<str:username>/', InstagramAccountDetailView.as_view(), name='instagram-account-detail'),
    # path('instagram/accounts/<str:username>/medias/', InstagramAccountMediaDetailView.as_view(), name='instagram-account-medias-detail'),
    # path('instagram/accounts/<str:username>/media_publish/', InstagramAccountMediaPublishView.as_view(), name='instagram-account-media-publish'),

    # path('instagram/test/', InstagramTestApi.as_view()),
]

