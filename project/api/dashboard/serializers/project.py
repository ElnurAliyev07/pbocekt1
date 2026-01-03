from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.urls import reverse_lazy
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.utils.crypto import get_random_string
from django.contrib.sites.models import Site
from django.contrib.auth import get_user_model
from django.utils import timezone

from django.utils.translation import gettext_lazy as _

from apps.workspace.models.membership_status import MembershipStatus
from apps.workspace.models.invitation_status import InvitationStatus

User = get_user_model()

from rest_framework import serializers

from apps.workspace.models import (
    Workspace,
    WorkspaceCategory,
    WorkspaceMember,
    WorkspaceProject,
    ProjectMember,
    Task,
    TaskAssignedMember,
    TaskInvitation,
    Subtask,
    SubtaskStatus,
    TaskSentTo
)

from .project_member import ProjectMemberListSerializer

class WorkspaceListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Workspace
        fields = (
            'id',
            'slug',
            'title',
            'description',
            'category',
            'workspace_members',
            'status',
            'created_date',
            'get_absolute_url'
        )

class ProjectListSerializer(serializers.ModelSerializer):
    creator = serializers.SerializerMethodField()
    tasks_count = serializers.SerializerMethodField()
    subtasks_count = serializers.SerializerMethodField()
    members_count = serializers.SerializerMethodField()
    project_members = ProjectMemberListSerializer(many=True)
    workspace = WorkspaceListSerializer()
    
    class Meta:
        model = WorkspaceProject
        fields = (
            'id',
            'title',
            'slug',
            'description',
            'workspace',
            'project_members',
            'get_absolute_url',
            'creator',
            'tasks_count',
            'subtasks_count',
            'members_count',
            'created_date',
            'planning'
        )
        read_only_fields = ('planning',)

    def get_creator(self, obj):
        if obj.creator.get_full_name():
            return obj.creator.get_full_name()
        return 'Admin User'
    
    def get_members_count(self, obj):
        return obj.members_count
    
    def get_tasks_count(self, obj):
        return obj.tasks_count
    
    def get_subtasks_count(self, obj):
        """
        Calculate the total number of subtasks across all tasks in the project.
        """
        return Subtask.objects.filter(task__project=obj).count()
    
class ProjectPostSerializer(ProjectListSerializer):
    creator = serializers.PrimaryKeyRelatedField(read_only=True)
    project_members = serializers.SerializerMethodField()
    workspace = serializers.SlugField(write_only=True)  # Sadece slug için tanımlandı
    slug = serializers.SlugField(read_only=True)

    def validate_title(self, value):
        workspace_slug = self.initial_data.get('workspace')  # Request verisinden workspace slug değerini al
        
        try:
            workspace = Workspace.objects.get(slug=workspace_slug)
        except Workspace.DoesNotExist:
            raise serializers.ValidationError(_("Workspace mevcut değil."))

        if WorkspaceProject.objects.filter(
            workspace=workspace,
            title__iexact=value
        ).exists():
            raise serializers.ValidationError(
                _("Bu workspace içinde bu başlıkta bir proje zaten mevcut.")
            )
        
        return value

    def validate(self, attrs):
        if not self.instance:  # Yeni oluşturma durumunda creator'ı ayarla
            attrs['creator'] = self.context['request'].user
        return super().validate(attrs)

    def get_project_members(self, obj):
        return ProjectMemberListSerializer(obj.project_members.all(), many=True).data

    def create(self, validated_data):
        creator = validated_data.pop('creator')
        workspace_slug = validated_data.pop('workspace')  # Validated data'dan slug'ı çıkar
        
        try:
            workspace = Workspace.objects.get(slug=workspace_slug)
        except Workspace.DoesNotExist:
            raise serializers.ValidationError(_("Workspace mevcut değil."))

        project = WorkspaceProject.objects.create(
            **validated_data,
            creator=creator,
            workspace=workspace  # Workspace örneğini kullan
        )
        
        ProjectMember.objects.create(
            user=creator, 
            role=MembershipStatus.Admin,
            project=project,
            status=InvitationStatus.ACCEPTED

        )
        
        # Workspace üyelerini al ve kullanıcıları kontrol et
        workspace_members = workspace.workspace_members.all()
        for member in workspace_members:
            if not member.user:  # Kullanıcı yoksa atla
                continue
            if member.user != creator:  # Yaratıcıyı tekrar ekleme
                ProjectMember.objects.get_or_create(
                    user=member.user,
                    project=project,
                    defaults={
                        'email': member.user.email,
                        'role': MembershipStatus.Member,  # Varsayılan rol
                        'status': InvitationStatus.ACCEPTED,
                    }
                )

        
        return project
        

class ProjectPutSerializer(ProjectListSerializer):
    creator = serializers.PrimaryKeyRelatedField(read_only=True)
    project_members = serializers.SerializerMethodField()
    workspace = serializers.SlugField(write_only=True)  # Sadece slug için tanımlandı
    slug = serializers.SlugField(read_only=True)

    def validate_title(self, value):
        workspace_slug = self.initial_data.get('workspace')  # Request verisinden workspace slug değerini al
        
        if not workspace_slug:
            if self.instance:
                workspace = self.instance.workspace
            else:
                raise serializers.ValidationError(_("Workspace bilgisi gerekli."))
        else:
            try:
                workspace = Workspace.objects.get(slug=workspace_slug)
            except Workspace.DoesNotExist:
                raise serializers.ValidationError(_("Workspace mevcut değil."))

        # Mevcut projenin kendi başlığı değil ise başka bir projeyle çakışma kontrolü yapılır
        if self.instance and WorkspaceProject.objects.filter(
            workspace=workspace,
            title__iexact=value
        ).exclude(id=self.instance.id).exists():
            raise serializers.ValidationError(
                _("Bu workspace içinde bu başlıkta farklı bir proje zaten mevcut.")
            )
        
        return value

    def get_project_members(self, obj):
        return ProjectMemberListSerializer(obj.project_members.all(), many=True).data

    def update(self, instance, validated_data):
        workspace_slug = validated_data.pop('workspace', None)  # Slug varsa al
        
        if workspace_slug:
            try:
                workspace = Workspace.objects.get(slug=workspace_slug)
            except Workspace.DoesNotExist:
                raise serializers.ValidationError(_("Workspace mevcut değil."))
            validated_data['workspace'] = workspace  # Workspace nesnesini ayarla
        
        return super().update(instance, validated_data)



