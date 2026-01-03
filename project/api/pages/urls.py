from django.urls import path, include

urlpatterns = [
    path('home/', include("api.pages.home.urls")),
    path('about/', include("api.pages.about.urls")),
    path('workspace/', include("api.pages.workspace.urls")),
    path('contact/', include("api.pages.contact.urls")),
    path('package/', include("api.pages.package.urls")),
]

