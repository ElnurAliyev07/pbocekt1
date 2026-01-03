from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from rest_framework import viewsets, status, generics, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from .models import Notification, NotificationType, NotificationSetting
from .serializers import NotificationSerializer, NotificationTypeSerializer, NotificationSettingSerializer
from .services import create_notification


class NotificationPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100


class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = NotificationPagination
    http_method_names = ['get', 'patch', 'head', 'options']
    
    def get_queryset(self):
        user = self.request.user
        return Notification.objects.filter(recipient=user).select_related(
            'notification_type', 'sender', 'workspace', 'content_type'
        )
    
    @action(detail=False, methods=['get'])
    def unread(self):
        """Get only unread notifications"""
        queryset = self.get_queryset().filter(is_read=False)
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
            
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def mark_all_read(self):
        """Mark all notifications as read"""
        self.get_queryset().filter(is_read=False).update(is_read=True)
        return Response({'status': 'All notifications marked as read'}, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['patch'])
    def mark_read(self, request, pk=None):
        """Mark a single notification as read"""
        notification = self.get_object()
        notification.mark_as_read()
        return Response({'status': 'Notification marked as read'}, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def unread_count(self):
        """Get count of unread notifications"""
        count = self.get_queryset().filter(is_read=False).count()
        return Response({'count': count})
    
    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Filter notifications by type"""
        notification_type = request.query_params.get('type')
        if not notification_type:
            return Response({'error': 'Notification type parameter is required'}, 
                            status=status.HTTP_400_BAD_REQUEST)
        
        queryset = self.get_queryset().filter(notification_type__code=notification_type)
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
            
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_workspace(self, request):
        """Filter notifications by workspace"""
        workspace_id = request.query_params.get('workspace_id')
        if not workspace_id:
            return Response({'error': 'Workspace ID parameter is required'}, 
                            status=status.HTTP_400_BAD_REQUEST)
        
        queryset = self.get_queryset().filter(workspace_id=workspace_id)
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
            
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class NotificationTypeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = NotificationType.objects.all()
    serializer_class = NotificationTypeSerializer
    permission_classes = [permissions.IsAuthenticated]


class NotificationSettingViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSettingSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'put', 'patch', 'head', 'options']
    
    def get_object(self):
        """Get or create notification settings for the current user"""
        settings, created = NotificationSetting.objects.get_or_create(user=self.request.user)
        return settings
    
    def list(self, request, *args, **kwargs):
        """Get the current user's notification settings"""
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
    
    def update(self, request, *args, **kwargs):
        """Update the current user's notification settings"""
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
