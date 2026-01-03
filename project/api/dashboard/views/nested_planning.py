from rest_framework.generics import CreateAPIView
from drf_spectacular.utils import extend_schema
from rest_framework.generics import UpdateAPIView
from rest_framework.response import Response
from rest_framework import status


from apps.workspace.models import Planning


from ..serializers.nested_planning import PlanningSerializer, PlanningUpdateSerializer


@extend_schema(tags=['Planning-Bulk'])
class PlanningBulkCreateAPIView(CreateAPIView):
    queryset = Planning.objects.all()
    serializer_class = PlanningSerializer
    


# @extend_schema(tags=['Planning-Bulk'])
# class PlanningBulkEditAPIView(UpdateAPIView):
#     queryset = Planning.objects.all()
#     serializer_class = PlanningSerializer

#     def update(self, request, *args, **kwargs):
#         planning_id = kwargs.get('pk')  # URL'den gelen 'pk' parametresi
#         try:
#             planning = Planning.objects.get(pk=planning_id)
#         except Planning.DoesNotExist:
#             return Response({"error": "Planning object does not exist."}, status=status.HTTP_404_NOT_FOUND)

#         serializer = self.get_serializer(planning, data=request.data, partial=True)

#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_200_OK)

#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
@extend_schema(tags=['Planning-Bulk'])
class PlanningBulkEditAPIView(UpdateAPIView):
    queryset = Planning.objects.all()
    serializer_class = PlanningUpdateSerializer
