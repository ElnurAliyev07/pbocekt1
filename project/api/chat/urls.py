from django.urls import path, include

from rest_framework.routers import DefaultRouter

from .views.task_message import TaskMessageListView

urlpatterns = [
    path('task-messages/', TaskMessageListView.as_view(), name='task-messages'),
]

