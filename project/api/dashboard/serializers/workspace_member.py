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

from django.utils.translation import gettext_lazy as _


User = get_user_model()

from rest_framework import serializers

from apps.workspace.models import (
    WorkspaceMember,
    Workspace
)
# from apps.user.api.serializers import UserListSerializer

from api.user.serializers import UserListSerializer
from ..serializers.key_label_field import KeyLabelField

class WorkspaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Workspace
        fields = '__all__'
        
        
class WorkspaceMemberListSerializer(serializers.ModelSerializer):
    user = UserListSerializer()
    workspace = WorkspaceSerializer()
    invited_by = UserListSerializer()

    class Meta:
        model = WorkspaceMember
        fields = '__all__'

    
    def to_representation(self, instance):
            """
            Customizes the GET response to include status as a dictionary.
            """
            representation = super().to_representation(instance)
            # Modify the status field for GET requests
            representation['role'] = {
                "key": instance.role,
                "label": instance.get_role_display(),
            }
            representation['status'] = {
                "key": instance.status,
                "label": instance.get_status_display(),
            }
            return representation
        
class WorkspaceMemberPostSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkspaceMember
        fields = (
            'email',
            'workspace',
            'role',
            'status'
        )

    def validate(self, data):
        # `email` alanını kontrol et
        email = data.get('email')
        workspace = data.get('workspace')

        if email and workspace:
            existing_member = WorkspaceMember.objects.filter(
                workspace=workspace,
                user__email=email
            )
            
            if existing_member.exists():
                raise serializers.ValidationError(
                    _("Bu e-posta adresi sisteme kayıtlıdır.")
                )
        
        return data