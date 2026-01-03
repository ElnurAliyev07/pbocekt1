from rest_framework.generics import ListAPIView
from drf_spectacular.utils import extend_schema

from rest_framework import status, permissions, filters

from django_filters.rest_framework import DjangoFilterBackend

from apps.chat.models import TaskMessage
from ..serializers.task_message import TaskMessageSerializer
from ..filters.task_message import TaskMessageFilter


@extend_schema(tags=['Chat'])
class TaskMessageListView(ListAPIView):
    queryset = TaskMessage.objects.all()
    serializer_class = TaskMessageSerializer
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_class = TaskMessageFilter
    permission_classes = [permissions.IsAuthenticated,]