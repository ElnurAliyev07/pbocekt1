from rest_framework.generics import RetrieveAPIView
from rest_framework import permissions
from drf_spectacular.utils import extend_schema


from ..serializers.statistic import DashboardStatisticSerializer


@extend_schema(tags=["Dashboard Main Page"])

class DashboardStatisticAPIView(RetrieveAPIView):
    serializer_class = DashboardStatisticSerializer

    permission_classes = (permissions.IsAuthenticated, )

    def get_object(self):
        """
        Return the logged-in user's instance for the 'me' endpoint.
        """
        obj = self.request.user  # Giriş yapmış kullanıcıyı alıyoruz
        self.check_object_permissions(self.request, obj)
        return obj
