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
from api.user.serializers import UserListSerializer

class TaskAssignedMemberListSerializer(serializers.ModelSerializer):
    user = UserListSerializer()

    class Meta:
        model = TaskAssignedMember
        fields = (
            'id',
            'user',
            'role'
        )
        
class TaskMemberInvitationSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(write_only=True)

    class Meta:
        model = Task
        fields = (
            'id',
            'email',
        )

    def validate(self, attrs):
        request = self.context['request']
        email = attrs.get('email')
        task = self.instance
        inviter = request.user

        if not email:
            raise serializers.ValidationError("Email is required.")

        if self.instance.assigned_members.all():
            for member in self.instance.assigned_members.all():
                if member and member.user.email == email:
                    raise serializers.ValidationError("This user is already a member of the task.")

        # Generate the unique token
        token = get_random_string(length=32)
        uid = urlsafe_base64_encode(force_bytes(task.id))
        encoded_email = urlsafe_base64_encode(force_bytes(email))

        # Create the invitation link
        current_site = Site.objects.get_current()
        accept_url = f"http://{current_site.domain}{reverse_lazy('task-accept-invite', kwargs={'uid': uid, 'token': token, 'email': encoded_email})}"
        login_url = f"http://{current_site.domain}{reverse_lazy('login')}"

        # Prepare the email content
        context = {
            'task': task,
            'inviter': inviter,
            'accept_url': accept_url,
            'is_login' : User.objects.filter(email=email).exists(),
            'login_url': login_url
        }
        subject = f"{inviter} sizi '{task.title}' taskina qoşulmağa dəvət edir."
        message = render_to_string('components/mail/task_invite.html', context)

        # Send the email
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
            html_message=message,
        )

        # Save the token in the database
        TaskInvitation.objects.create(task=task, email=email, token=token)

        return attrs
   

class TaskAddMemberSerializer(serializers.ModelSerializer):
    member_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Task
        fields = (
            'id',
            'member_id'
        )

    def create(self, validated_data):
        member_id = validated_data.pop('member_id')
        return member_id
    
    def update(self, instance, validated_data):
        # Handle file: retain existing file if no new file is uploaded
        user = User.objects.get(id=validated_data.get('member_id'))
        TaskAssignedMember.objects.create(
            user = user,
            role='Adi üzv',
            task=instance
        )

        return super().update(instance, validated_data)
    
    def validate(self, attrs):
        user = User.objects.get(id=attrs['member_id'])

        if TaskAssignedMember.objects.get(user=user):
            raise ValidationError('This user is already member of this task')
        
        return super().validate(attrs)
    

class TaskSendToSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(write_only=True)

    class Meta:
        model = TaskSentTo
        fields = (
            'id',
            'email',
            'task'
        )

    def validate(self, attrs):
        request = self.context['request']
        email = attrs.get('email')
        task = attrs.get('task')
        inviter = request.user

        if not email:
            raise serializers.ValidationError("Email is required.")
        if not task.completed:
            raise serializers.ValidationError('Task must be completed before sharing.')
        

        try:
            user = User.objects.get(email=email)
            try:
                sended_to = TaskSentTo.objects.get(task=task, user=user)
                if sended_to:
                    raise serializers.ValidationError('Task is already sent to this email')
            except TaskSentTo.DoesNotExist:
                sended_to = None
        except User.DoesNotExist:
            user = None

        # Prepare the email content
        current_site = Site.objects.get_current()
        send_url = f"http://{current_site.domain}/{task.get_absolute_url()}"
        login_url = f"http://{current_site.domain}{reverse_lazy('login')}"

        context = {
            'task': task,
            'inviter': inviter,
            'send_url': send_url,
            'is_login': user is not None,
            'login_url': login_url
        }
        subject = "Taska nəzər"
        message = render_to_string('components/mail/task_send_to.html', context)

        # Send the email
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
            html_message=message,
        )

        self.context['user'] = user

        return attrs

    def create(self, validated_data):
        validated_data.pop('email', None)
        user = self.context.get('user')

        if user:
            validated_data['user'] = user

        return TaskSentTo.objects.create(**validated_data)