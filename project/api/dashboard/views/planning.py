from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

from rest_framework.generics import ListCreateAPIView, CreateAPIView, ListAPIView, RetrieveUpdateDestroyAPIView, DestroyAPIView
from rest_framework import status, permissions, filters
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny


from django_filters.rest_framework import DjangoFilterBackend

from drf_spectacular.utils import extend_schema

from apps.workspace.models import Planning, PlanningPost, PlanningPostStatus, PlanningPostType, PlanningPostAssigner, Workspace, WorkspaceMember

from apps.social_medias.models import SocialAccount

from utils.api.mixins.response import CustomResponseMixin
from utils.api.pagination.page_number_pagination import CustomPageNumberPagination


from api.user.serializers import UserListSerializer

from ..serializers.planning import PlanningSerializer, PlanningPostListSerializer, PlanningPostStatusSerializer, PlanningInputSerializer, PlanningPostInputSerializer, PlanningPostTypeSerializer, PlanningPostAssignerInputSerializer, PlanningPostAssignerSerializer
from ..serializers.social_account import InstagramSocialAccountCreateSerializer


from ..filters.planning import PlanningFilter, PlanningPostFilter

User = get_user_model()


@extend_schema(tags=['Planning'])
class PlanningListCreateAPIView(ListCreateAPIView):
    queryset = Planning.objects.all()
    serializer_class = PlanningInputSerializer
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_class = PlanningFilter
    
    def get_serializer_class(self):
        if self.request.method == 'GET' :
            self.serializer_class = PlanningSerializer
        return super().get_serializer_class()

    
    
    
@extend_schema(tags=['Planning'])
class PlanningRetrieveUpdateDestroyAPIView(CustomResponseMixin, RetrieveUpdateDestroyAPIView):
    queryset = Planning.objects.all()
    serializer_class = PlanningInputSerializer
    
    def get_serializer_class(self):
        if self.request.method == 'GET' :
            self.serializer_class = PlanningSerializer
        return super().get_serializer_class()
    
    
    
# @extend_schema(tags=['Planning'])
# class PlanningPlatformCreateAPIView(CreateAPIView):
#     queryset = PlanningPlatform.objects.all()
#     serializer_class = PlanningPlatformSerializer
    

# @extend_schema(tags=['Planning'])
# class PlanningPlatformUpdateDeleteAPIView(CustomResponseMixin, RetrieveUpdateDestroyAPIView):
#     queryset = PlanningPlatform.objects.all()
#     serializer_class = PlanningPlatformSerializer
    
@extend_schema(tags=['Planning'])
class SocialAccountDeleteAPIView(CustomResponseMixin, APIView):
    def post(self, request, *args, **kwargs):
        try:
            social_account = SocialAccount.objects.get(pk=kwargs.get('pk'))
            social_account.planning = None
            social_account.save()
            return Response(
                {"message": _("Social account planning has been removed successfully")},
                status=status.HTTP_200_OK
            )
        except SocialAccount.DoesNotExist:
            return Response(
                {"message": _("Social account not found")},
                status=status.HTTP_404_NOT_FOUND
            )
    

@extend_schema(tags=['Planning'])
class InstagramSocialAccountCreateAPIView(CreateAPIView):
    serializer_class = InstagramSocialAccountCreateSerializer



 
@extend_schema(tags=['Planning'])
class PlanningPostListCreateAPIView(ListCreateAPIView):
    queryset = PlanningPost.objects.all()
    serializer_class = PlanningPostInputSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = CustomPageNumberPagination
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_class = PlanningPostFilter
    search_fields = ['type__title', 'content']

    def get_serializer_class(self):
        if self.request.method == 'GET' :
            self.serializer_class = PlanningPostListSerializer
        return super().get_serializer_class()
    
    def get_queryset(self):

        user = self.request.user


        workspace_ids = WorkspaceMember.objects.filter(user=user).values_list('workspace_id', flat=True)
        return PlanningPost.objects.filter(planning__project__workspace__id__in=workspace_ids)

    

    # def get_queryset(self):
    #     user = self.request.user
    #     workspace_slug = self.request.headers.get('X-Workspace-Slug')

    #     if workspace_slug:
    #         try:
    #             workspace = Workspace.objects.get(slug=workspace_slug)
    #             if not WorkspaceMember.objects.filter(user=user, workspace=workspace).exists():
    #                 return PlanningPost.objects.none() # User is not a member of the requested workspace
                
    #             return super().get_queryset().filter(planning__project__workspace=workspace)
    #         except Workspace.DoesNotExist:
    #             return PlanningPost.objects.none() # Workspace not found

    #     # If no workspace slug is provided, try to get the user's first workspace
    #     workspace_member = WorkspaceMember.objects.filter(user=user).first()
    #     if workspace_member:
    #         return super().get_queryset().filter(planning__project__workspace=workspace_member.workspace)
        
    #     return PlanningPost.objects.none() # User is not a member of any workspace
    
    
    
@extend_schema(tags=['Planning'])
class PlanningPostUpdateDeleteAPIView(CustomResponseMixin, RetrieveUpdateDestroyAPIView):
    queryset = PlanningPost.objects.all()
    serializer_class = PlanningPostInputSerializer
    
    def get_serializer_class(self):
        if self.request.method == 'GET' :
            self.serializer_class = PlanningPostListSerializer
        return super().get_serializer_class()


@extend_schema(tags=['Planning'])
class PlanningPostAssignerUpdateDeleteAPIView(CustomResponseMixin, RetrieveUpdateDestroyAPIView):
    queryset = PlanningPostAssigner.objects.all()
    serializer_class = PlanningPostAssignerInputSerializer

    def get_serializer_class(self):
        if self.request.method == 'GET' :
            self.serializer_class = PlanningPostAssignerSerializer
        return super().get_serializer_class()
    
    
    
@extend_schema(tags=['Planning'])
class PlanningPostTypeListAPIView(ListAPIView):
    queryset = PlanningPostType.objects.all()
    serializer_class = PlanningPostTypeSerializer

@extend_schema(tags=['Planning'])
class PlanningPostStatusListAPIView(APIView):
    def get(self, request, *args, **kwargs):
        # WorkspaceStatus sınıfındaki tüm status seçeneklerini listeleyelim
        status_choices = PlanningPostStatus.choices
        data = [
            {
                'key': choice[0],  # 'personal' ya da 'public'
                'label': _(choice[1])  # Açıklamayı çevirecek olan gettext_lazy
            }
            for choice in status_choices
        ]
        return Response(data, status=status.HTTP_200_OK)
    

@extend_schema(tags=['Planning'])
class PlanningUsersListAPIView(ListAPIView):
    queryset = User.objects.all()
    serializer_class = UserListSerializer
    

    
    