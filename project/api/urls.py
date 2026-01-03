from django.urls import path, include

urlpatterns = [
    path('dashboard/', include("api.dashboard.urls")),
    path('dashboard/wallet/', include("api.wallet.urls")),
    path('vacancy/', include("api.vacancy.urls")),
    path('blogs/', include("api.blog.urls")),
    path('packages/', include("api.package.urls")),
    path('users/', include("api.user.urls")),
    path('data/', include("api.data.urls")),
    path('pages/', include("api.pages.urls")),
    path('chat/', include("api.chat.urls")),
    path('files/', include("api.documents.urls")),
    path('config/', include("api.config.urls")),
    path('reserves/', include("api.reserve.urls")),
    path('notifications/', include("api.notifications.urls")),
    path('social-medias/', include("api.social_medias.urls")),
    path('portfolios/', include("api.portfolio.urls")),
]

