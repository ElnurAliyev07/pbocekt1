from django.contrib.auth import get_user_model

User = get_user_model()

from rest_framework import serializers

from .workspace_member import WorkspaceMemberListSerializer
from .workspace_category import WorkspaceCategorySerializer

from apps.workspace.models import (
    Workspace,
    WorkspaceMember,
    WorkspaceCategory
)

from apps.workspace.models.membership_status import MembershipStatus
from apps.workspace.models.invitation_status import InvitationStatus

from apps.notifications.utils import should_notify_user
from apps.notifications.models import NotificationType
from apps.notifications.services import create_notification
from django.utils.translation import gettext_lazy as _



class WorkspaceListSerializer(serializers.ModelSerializer):
    workspace_project_count = serializers.SerializerMethodField()
    members_count = serializers.SerializerMethodField()
    tasks_count = serializers.SerializerMethodField()
    user_role = serializers.SerializerMethodField()  # New field
    workspace_members = WorkspaceMemberListSerializer(many=True)
    category = WorkspaceCategorySerializer()
    class Meta:
        model = Workspace
        fields = (
            'id',
            'slug',
            'title',
            'description',
            'category',
            'user_role',
            'workspace_members',
            'status',
            'creator',
            'workspace_project_count',
            'members_count',
            'tasks_count',
            'created',
            'get_absolute_url'
        )
    
    
    def get_workspace_project_count(self, obj):
        return obj.workspace_project_count
    
    def get_members_count(self, obj):
        return obj.members_count
    
    def get_tasks_count(self, obj):
        return obj.tasks_count
    
    def get_user_role(self, obj):
        """Retrieve the role of the requesting user in the workspace."""
        user = self.context['request'].user
        # Get the workspace member entry for this user
        membership = obj.workspace_members.filter(user=user).first()
        return membership.role if membership else None
    
    def to_representation(self, instance):
            """
            Customizes the GET response to include status as a dictionary.
            """
            representation = super().to_representation(instance)
            # Modify the status field for GET requests
            representation['status'] = {
                "key": instance.status,
                "label": instance.get_status_display(),
            }
            return representation
        
class WorkspacePostSerializer(WorkspaceListSerializer):
    creator = serializers.PrimaryKeyRelatedField(read_only=True)
    workspace_members = serializers.SerializerMethodField()
    category = serializers.PrimaryKeyRelatedField(queryset=WorkspaceCategory.objects.all(), required=False)
    slug = serializers.SlugField(read_only = True)

    def validate(self, attrs):
        request = self.context['request']
        if not self.instance:
            attrs['creator'] = request.user
        return super().validate(attrs)
    
    def validate_title(self, value):
        # Get the instance id if it's being updated
        id = self.instance.id if self.instance else None
        creator = self.instance.creator if self.instance else None
        # Check for existing titles, excluding the current instance if it exists
        # if Workspace.objects.filter(title__iexact=value, creator=creator).exclude(id=id).exists():
        #     raise serializers.ValidationError("This title already exists. Please choose a different one.")
        return value
    
    def create(self, validated_data):
        creator = validated_data.pop('creator')
        workspace = Workspace.objects.create(**validated_data, creator=creator)
        
        WorkspaceMember.objects.create(
            user=creator, 
            role=MembershipStatus.Admin,
            workspace=workspace,
            status=InvitationStatus.ACCEPTED
        )
        workspace_users = workspace.workspace_members.all()
        for user in workspace_users:
            if should_notify_user(user.user, NotificationType.WORKSPACE_CREATED):
                create_notification(
                    recipient=user.user,
                    notification_type_code=NotificationType.WORKSPACE_CREATED,
                    title=_("Yeni virtual ofis yaradıldı"),
                    message=_("Sizin üçün virtual ofis yaradıldı: '{}'").format(workspace.title),
                    sender=creator,
                    workspace=workspace,
                    content_object=workspace,
                    url=f"/workspaces/{workspace.id}/"
                )
        return workspace

    def get_workspace_members(self, obj):
        return WorkspaceMemberListSerializer(obj.workspace_members.all(), many=True).data
