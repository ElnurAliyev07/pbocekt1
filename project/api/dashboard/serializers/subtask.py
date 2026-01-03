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
from django.contrib.contenttypes.models import ContentType

User = get_user_model()

from rest_framework import serializers

from apps.workspace.models import (
    TaskAssignedMember,
    Subtask,
    SubtaskStatus,
    SubtaskStatusHistory,
    SubtaskType
)
from apps.user.api.serializers import UserListSerializer
from apps.documents.models import File

from api.documents.serializers import FileSerializer

from utils.api.serialiers.base_64 import Base64FileField
from utils.api.mixins.file_handler import FileHandlerMixin

from api.dashboard.serializers.task_member import TaskAssignedMemberListSerializer
from api.dashboard.serializers.task import TaskListSerializer


class SubtaskStatusHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = SubtaskStatusHistory
        fields = "__all__"


class SubtaskTypeListSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubtaskType
        fields = ('id', 'type')
        
class SubtaskListSerializer(serializers.ModelSerializer):
    assigned_user = serializers.SerializerMethodField()
    subtask_task_admin = serializers.SerializerMethodField()
    subtask_files = serializers.SerializerMethodField()
    task = TaskListSerializer()
    next_subtask = serializers.SerializerMethodField()
    # previous_subtasks = serializers.SerializerMethodField()
    subtask_status = serializers.SerializerMethodField()
    feedback_files = serializers.SerializerMethodField()
    status_history = SubtaskStatusHistorySerializer(many = True)
    subtask_types = SubtaskTypeListSerializer(many=True)
    
    class Meta:
        model = Subtask
        fields = (
            'id',
            'job',
            'subtask_creator',
            'task',
            'started_date',
            'deadline',
            'content',
            'subtask_files',
            'completed',
            'assigned_to',
            'assigned_user',
            'subtask_task_admin',
            'next_subtask',
            'previous_subtasks',
            'subtask_status',
            'subtask_checker',
            'feedback_text',
            'feedback_files',
            'status_history',
            'subtask_types'
        )
    
    def get_next_subtask(self, obj):
        if obj.next_subtask:
            return SubtaskListSerializer(obj.next_subtask,context={'request': self.context.get('request')}).data

   

    def get_assigned_user(self, obj):
        if obj.assigned_to:
            return TaskAssignedMemberListSerializer(obj.assigned_to,context={'request': self.context.get('request')}).data

    def get_subtask_task_admin(self, obj):
        admins = obj.task.assigned_members.filter(role='Admin')
        return TaskAssignedMemberListSerializer(admins, many=True).data


    def get_subtask_status(self, obj):
        if obj.subtask_status:
            return {
                "status": obj.subtask_status,
                "status_display": obj.get_subtask_status_display()
            }
    def get_subtask_files(self, obj):
        return FileSerializer(obj.subtask_files, many=True, context={'request': self.context.get('request')}).data if obj.subtask_files else None
    
    def get_feedback_files(self, obj):
        return FileSerializer(obj.feedback_files, many=True, context={'request': self.context.get('request')}).data if obj.feedback_files else None
        

class SubtaskPostSerializer(serializers.ModelSerializer):
    subtask_creator = serializers.PrimaryKeyRelatedField(read_only=True)
    completed = serializers.SerializerMethodField()
    started_date = serializers.DateTimeField()
    deadline = serializers.DateTimeField()
    assigned_to = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        required=True
    )
    subtask_files = serializers.ListField(
        child=Base64FileField(),
        required=False,
        allow_empty=True,
        write_only=True
    )
    subtask_checker = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        required=False
    )
    next_subtask_temp_id = serializers.IntegerField(required=False, allow_null=True)  # Geçici ID alanı

    class Meta:
        model = Subtask
        fields = (
            "id",
            "job",
            "subtask_creator",
            "task",
            "started_date",
            "deadline",
            "content",
            "subtask_files",
            "completed",
            "assigned_to",
            "subtask_checker",
            "next_subtask_temp_id",
        )

    def create(self, validated_data):
        files = validated_data.pop('subtask_files', [])
        subtask = Subtask.objects.create(**validated_data)
        # # Many-to-Many alanını güncelle
        content_type = ContentType.objects.get_for_model(Subtask)
        for file_data in files:
            file = File.objects.create(
                content_type=content_type,
                object_id=subtask.pk,
                file=file_data,
                user=self.context['request'].user
            )
            subtask.subtask_files.add(file)  # Many-to-Many alanına ekleme

        return subtask

    
    def validate(self, attrs):
        request = self.context["request"]

        # Subtask yaradılarkən istifadəçini təyin etmək
        if not self.instance:
            attrs["subtask_creator"] = request.user

        # Vaxt məlumatlarının doğrulanması
        started_date = attrs.get("started_date")
        deadline = attrs.get("deadline")

        if started_date and deadline:
            if deadline <= started_date:
                raise serializers.ValidationError(
                    {"deadline": "Son tarix başlanğıc tarixindən sonra olmalıdır."}
                )

        if started_date and started_date < timezone.now():
            raise serializers.ValidationError(
                {"started_date": "Başlanğıc tarixi keçmişdə ola bilməz."}
            )

        # `assigned_to` doğrulaması
        assigned_user = attrs.get("assigned_to")
        task = attrs.get("task")

        if assigned_user and task:
            task_member = TaskAssignedMember.objects.filter(
                user=assigned_user, task=task
            ).first()
            
            if not task_member:
                task_member = TaskAssignedMember.objects.create(
                    user=assigned_user, task=task
                )

            attrs["assigned_to"] = task_member

        # Aktif zaman dilimi doğrulaması
        if assigned_user and started_date and deadline:
            overlapping_subtasks = Subtask.objects.filter(
                assigned_to__user=assigned_user,  # Kullanıcının tüm Subtask'ları
                started_date__lt=deadline,       # Başlangıcı yeni Subtask'ın bitişinden önce
                deadline__gt=started_date        # Bitişi yeni Subtask'ın başlangıcından sonra
            ).exclude(id=self.instance.id if self.instance else None)  # Güncellemeler için mevcut Subtask hariç

            if overlapping_subtasks.exists():
                raise serializers.ValidationError({
                    "non_field_errors": "Belirtilen zaman dilimi kullanıcının başka bir aktif dönemiyle çakışıyor."
                })

        return attrs


    def get_completed(self, obj):
        return obj.completed



class SubtaskBulkCreateSerializer(serializers.Serializer):
    subtasks = SubtaskPostSerializer(many=True)

    def create(self, validated_data):
        subtask_data_list = validated_data['subtasks']
        temp_subtask_map = {}
        created_subtasks = []

        request = self.context['request']  # Request context to access user info

        # İlk döngü: Subtask'ları oluştur
        for index, subtask_data in enumerate(subtask_data_list):
            files = subtask_data.pop('subtask_files', [])  # File alanını ayır
            next_temp_id = subtask_data.pop('next_subtask_temp_id', None)
            subtask = Subtask.objects.create(**subtask_data)

            # File varsa ilişkilendir
            if files:
                content_type = ContentType.objects.get_for_model(Subtask)
                for file_data in files:
                    file = File.objects.create(
                        content_type=content_type,
                        object_id=subtask.id,
                        file=file_data,
                        user=request.user
                    )
                    subtask.subtask_files.add(file)  # Many-to-Many alanına ekleme


            temp_subtask_map[index] = subtask
            created_subtasks.append((subtask, next_temp_id))

        # İkinci döngü: next_subtask ilişkilerini kur
        for subtask, next_temp_id in created_subtasks:
            if next_temp_id is not None and next_temp_id in temp_subtask_map:
                subtask.next_subtask = temp_subtask_map[next_temp_id]
                subtask.save()

        return [subtask for subtask, _ in created_subtasks]





class SubtaskStartSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subtask
        fields = ('subtask_status', )


class SubtaskCompleteSerializer(serializers.ModelSerializer):
    feedback_text = serializers.CharField(allow_blank=True, required=False)
    feedback_files = serializers.ListField(
        child=Base64FileField(), required=False
    )

    class Meta:
        model = Subtask
        fields = ['feedback_text', 'feedback_files']

    def validate(self, attrs):
        feedback_text = attrs.get('feedback_text')
        feedback_files = attrs.get('feedback_files')

        # En az birinin zorunlu olduğuna dair validasyon
        if not feedback_text and not feedback_files:
            raise serializers.ValidationError(
                {"detail": "Subtask tamamlanması üçün ya feedback metni, ya da feedback dosyası göndərilməlidir."}
            )
        return attrs
    

class NextSubtaskUpdateSerializer(serializers.Serializer):
    started_date = serializers.DateTimeField(required=True, help_text="The start date of the next subtask.")
    deadline = serializers.DateTimeField(required=True, help_text="The deadline of the next subtask.")

# Ana serializer
class SubtaskRejectSerializer(serializers.ModelSerializer):
    started_date = serializers.DateTimeField(required=True)
    deadline = serializers.DateTimeField(required=True)
    rejected_reason = serializers.CharField(required=True, help_text="The reason why the subtask is rejected.")
    next_subtask_updates = NextSubtaskUpdateSerializer(many=True, required=False)

    class Meta:
        model = Subtask
        fields = ['started_date', 'deadline', 'rejected_reason', 'next_subtask_updates']

    def validate(self, attrs):
        if self.instance and self.instance.subtask_status != 'completed':
            raise serializers.ValidationError({
                    "non_field_errors": "Bu işlem yalnızca tamamlanmış (completed) subtasks için yapılabilir."
            })
        assigned_user = self.instance.assigned_to.user if self.instance else None
        started_date = attrs.get('started_date')
        deadline = attrs.get('deadline')

        # Zaman çakışması kontrolü (Ana Subtask için)
        if assigned_user and started_date and deadline:
            overlapping_subtasks = Subtask.objects.filter(
                assigned_to__user=assigned_user,
                started_date__lt=deadline,
                deadline__gt=started_date
            ).exclude(task=self.instance.task.id if self.instance else None)

            if overlapping_subtasks.exists():
                raise serializers.ValidationError({
                    "non_field_errors": "Belirtilen zaman dilimi kullanıcının başka bir aktif dönemiyle çakışıyor."
                })

        # `rejected_reason` kontrolü
        if not attrs.get('rejected_reason'):
            raise serializers.ValidationError("`rejected_reason` alanı boş bırakılamaz.")

        # Next subtasks için zaman çakışması kontrolü
        next_subtask_updates = attrs.get('next_subtask_updates', [])
        if next_subtask_updates:
            for update in next_subtask_updates:
                next_started_date = update.get('started_date')
                next_deadline = update.get('deadline')

                if assigned_user and next_started_date and next_deadline:
                    overlapping_next_subtasks = Subtask.objects.filter(
                        assigned_to__user=assigned_user,
                        started_date__lt=next_deadline,
                        deadline__gt=next_started_date
                    ).exclude(task=self.instance.task.id if self.instance else None)

                    if overlapping_next_subtasks.exists():
                        raise serializers.ValidationError({
                            "non_field_errors": "Zincirdeki bir sonraki subtask'ın zamanı, başka bir aktif dönemiyle çakışıyor."
                        })

        return attrs

    def update_next_subtasks(self, instance, next_subtask_updates):
        """
        Zincirdeki tüm 'next_subtask' öğelerini günceller.
        """
        next_subtask = instance.next_subtask
        for update in next_subtask_updates:
            if next_subtask:
                next_subtask.started_date = update.get('started_date')
                next_subtask.deadline = update.get('deadline')
                next_subtask.save()
                next_subtask = next_subtask.next_subtask

    def update(self, instance, validated_data):
        next_subtask_updates = validated_data.pop('next_subtask_updates', [])
        self.update_next_subtasks(instance, next_subtask_updates)

        instance.subtask_status = 'must_be_done_again'
        instance.started_date = validated_data['started_date']
        instance.deadline = validated_data['deadline']
        instance.rejected_reason = validated_data['rejected_reason']
        instance.save()
        return instance

    

class SubtaskCompletedSerializer(SubtaskListSerializer):

    def update(self, instance, validated_data):
        validated_data['completed'] = not instance.completed
        instance = super().update(instance, validated_data)
        task = instance.task
        if all(subtask.completed for subtask in task.subtasks.all()):
            task.completed = True
        else:
            task.completed = False
        task.save()
        return instance
    

class SubtaskAddMemberSerializer(serializers.ModelSerializer):
    member_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Subtask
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
    

class SubtaskAcceptedSerializer(SubtaskListSerializer):

    def update(self, instance, validated_data):
        if instance.status.status_name == 'In progress':
            instance.status.status_name = 'Accepted'
            instance.status.save()
        return super().update(instance, validated_data)
    

class SubtaskAddNoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubtaskStatus
        fields = (
            'id',
            'note'
        )

    def update(self, instance, validated_data):
        if instance.status_name == 'Accepted':
            instance.status_name = 'In progress'
            instance.save()
        if instance.subtask.completed == True:
            instance.subtask.completed = False
            instance.subtask.save()
        return super().update(instance, validated_data)


