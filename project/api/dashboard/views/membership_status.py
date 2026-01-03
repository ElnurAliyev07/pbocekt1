from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from apps.workspace.models import MembershipStatus
from django.utils.translation import gettext_lazy as _


from drf_spectacular.utils import extend_schema


@extend_schema(tags=['Status'])
class MembershipStatusListView(APIView):
    """
    Workspace status seçeneklerini listeleyen API
    """
    def get(self, request, *args, **kwargs):
        # WorkspaceStatus sınıfındaki tüm status seçeneklerini listeleyelim
        status_choices = MembershipStatus.choices
        data = [
            {
                'key': choice[0],  # 'personal' ya da 'public'
                'label': _(choice[1])  # Açıklamayı çevirecek olan gettext_lazy
            }
            for choice in status_choices
        ]
        return Response(data, status=status.HTTP_200_OK)
