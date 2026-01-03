from rest_framework.response import Response
from rest_framework import status

class CustomResponseMixin:
    """
    Provides reusable response structures for all CRUD operations.
    """
    def create(self, request, *args, **kwargs):
        response = super().create(request, *args, **kwargs)
        return Response(
           response.data
        , status=status.HTTP_201_CREATED)

    def retrieve(self, request, *args, **kwargs):
        response = super().retrieve(request, *args, **kwargs)
        return Response(
           response.data
        , status=status.HTTP_200_OK)

    def update(self, request, *args, **kwargs):
        response = super().update(request, *args, **kwargs)
        return Response(
             response.data
        , status=status.HTTP_200_OK)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response({
            "success": True,
            "message": "Successfully deleted",
        }, status=status.HTTP_200_OK)
    
    def perform_destroy(self, instance):
        instance.delete()
