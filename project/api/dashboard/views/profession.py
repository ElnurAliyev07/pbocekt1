from rest_framework.generics import ListAPIView

from apps.workspace.models.profession import Profession

from ..serializers.profession import ProfessionSerializer
from drf_spectacular.utils import extend_schema


@extend_schema(tags=['Profession'])
class ProfessionListAPIView(ListAPIView):
    queryset = Profession.objects.all()
    serializer_class = ProfessionSerializer