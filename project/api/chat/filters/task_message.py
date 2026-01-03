from django_filters import rest_framework as filters
from apps.chat.models import TaskMessage


class TaskMessageFilter(filters.FilterSet):
    task_id = filters.CharFilter(field_name="task__id", lookup_expr="iexact")

    class Meta:
        model = TaskMessage
        fields = ["task_id"]
