# filters.py
from django.utils import timezone
from datetime import timedelta
from django_filters import rest_framework as filters
from apps.workspace.models import Workspace, WorkspaceCategory

class WorkspaceFilter(filters.FilterSet):
    category = filters.ModelChoiceFilter(
        queryset=WorkspaceCategory.objects.all(),
        label="Category"  # Label in English
    )
    date_range = filters.ChoiceFilter(
        choices=[
            ('last_day', 'Last Day'),
            ('last_week', 'Last Week'),
            ('last_month', 'Last Month'),
            ('last_year', 'Last Year')
        ],
        method='filter_by_date_range',
        label="Date Range"  # Label in English
    )
    is_creator = filters.BooleanFilter(
        method='filter_by_creator',
        label="Is Creator?"  # Label in English
    )

    class Meta:
        model = Workspace
        fields = ['date_range', 'category', 'is_creator']

    def filter_by_date_range(self, queryset, name, value):
        now = timezone.now()
        if value == 'last_day':
            return queryset.filter(created__gte=now - timedelta(days=1))
        if value == 'last_week':
            return queryset.filter(created__gte=now - timedelta(weeks=1))
        elif value == 'last_month':
            return queryset.filter(created__gte=now - timedelta(days=30))
        elif value == 'last_year':
            return queryset.filter(created__gte=now - timedelta(days=365))
        return queryset

    def filter_by_creator(self, queryset, name, value):
        user = self.request.user
        if value:  # If is_creator is True
            return queryset.filter(creator=user)
        else:  # If is_creator is False
            return queryset.filter(workspace_members__user=user).exclude(creator=user).distinct()
