import django_filters
from apps.reserve.models import Post


class ReservePostFilter(django_filters.FilterSet):
    planning_post = django_filters.NumberFilter(field_name='planning_post__id')

    class Meta:
        model = Post
        fields = ["planning_post", ]
