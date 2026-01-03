from django_filters import rest_framework as filters
from apps.workspace.models import Planning, PlanningPost


class PlanningFilter(filters.FilterSet):
    workspace_slug = filters.CharFilter(field_name="project__workspace__slug", lookup_expr="iexact")

    class Meta:
        model = Planning
        fields = ["workspace_slug"]


class PlanningPostFilter(filters.FilterSet):
    planning_id= filters.CharFilter(field_name="planning__id", lookup_expr="iexact")
    workspace_id = filters.CharFilter(field_name="planning__project__workspace__id", lookup_expr="iexact")
    date_from = filters.DateTimeFilter(field_name="date", lookup_expr="date__gte")
    date_to = filters.DateTimeFilter(field_name="date", lookup_expr="date__lte")
    date_range = filters.DateFromToRangeFilter(field_name="date")
    status = filters.CharFilter(field_name="status", lookup_expr="iexact")

    class Meta:
        model = PlanningPost
        fields = ["planning_id", "workspace_id", "date_from", "date_to", "date_range", "status"]