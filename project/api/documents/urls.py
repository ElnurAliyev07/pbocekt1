from django.urls import path
from .views import FileListCreateView, FileRetrieveUpdateDestroyView

urlpatterns = [
    path('', FileListCreateView.as_view(), name='file-list-create'),
    path('<int:pk>/', FileRetrieveUpdateDestroyView.as_view(), name='file-detail'),
    
]
