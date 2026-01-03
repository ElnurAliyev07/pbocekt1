from django.utils.translation import gettext_lazy as _

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import extend_schema


from apps.social_medias.models import SocialMediaPlatform



@extend_schema(tags=['Social platfotms'])
class PlatformListAPIView(APIView):
    """
    Workspace status seçeneklerini listeleyen API
    """
    def get(self, request, *args, **kwargs):
        # WorkspaceStatus sınıfındaki tüm status seçeneklerini listeleyelim
        status_choices = SocialMediaPlatform.choices
        data = [
            {
                'key': choice[0],  # 'personal' ya da 'public'
                'label': _(choice[1])  # Açıklamayı çevirecek olan gettext_lazy
            }
            for choice in status_choices
        ]
        return Response(data, status=status.HTTP_200_OK)
