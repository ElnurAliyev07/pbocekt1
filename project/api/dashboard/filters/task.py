import django_filters
from apps.workspace.models import Task

class TaskFilter(django_filters.FilterSet):
    project_slug = django_filters.CharFilter(field_name="project__slug", lookup_expr='exact', label="Project Slug")
    user = django_filters.NumberFilter(method='filter_by_assigned_user', label="Assigned User")
    
    class Meta:
        model = Task
        fields = ['project_slug', 'user']

    def filter_by_assigned_user(self, queryset, name, value):
        """
        Custom filter to filter tasks by assigned user.
        """
        return queryset.filter(assigned_members__user_id=value)