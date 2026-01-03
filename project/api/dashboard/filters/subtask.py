import django_filters
from apps.workspace.models import Subtask

class SubtaskFilter(django_filters.FilterSet):
    task = django_filters.NumberFilter(field_name='task__id')

    class Meta:
        model = Subtask
        fields = ['task',]