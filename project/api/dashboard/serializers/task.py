
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.contrib.contenttypes.models import ContentType


from drf_spectacular.utils import extend_schema_field, extend_schema_serializer
from drf_spectacular.types import OpenApiTypes


from apps.workspace.models.task import Platform
from apps.workspace.models.planning import PlanningPost
from apps.workspace.models.membership_status import MembershipStatus
from apps.documents.models import File

from apps.reserve.models.post import Post, PlatformSpecificSchedule, PlatformSpecificScheduleMedia, PostMedia, Hashtag, MentionedUser



from api.documents.serializers import FileSerializer

from utils.api.serialiers.base_64 import Base64FileField
from utils.api.mixins.file_handler import FileHandlerMixin



User = get_user_model()

from rest_framework import serializers

from apps.workspace.models import (
    WorkspaceProject,
    Task,
    TaskAssignedMember,
    Subtask,
    TaskStatusHistory,
    SubtaskType
)
from apps.user.api.serializers import UserListSerializer

from ..serializers.task_member import TaskAddMemberSerializer, TaskAssignedMemberListSerializer
from ..serializers.project import WorkspaceListSerializer


from ..serializers.planning import (
    PlanningPostAssignerSerializer,
    PlanningPostTypeSerializer,
    PlanningSerializer
)

class TaskStatusHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskStatusHistory
        fields = "__all__"

class PlanningPostSerializer(serializers.ModelSerializer):
    planning_post_assigners = PlanningPostAssignerSerializer(many = True)
    type = PlanningPostTypeSerializer(read_only=True)
    planning = PlanningSerializer(read_only=True)

    class Meta:
        model = PlanningPost
        fields = '__all__'


class PlatformSerializer(serializers.ModelSerializer):
    class Meta:
        model = Platform
        fields = ('id', 'title', 'link')
        
class ProjectListSerializer(serializers.ModelSerializer):
    workspace = WorkspaceListSerializer()
    class Meta:
        model = WorkspaceProject
        fields = (
            'id',
            'title',
            'slug',
            'description',
            'get_absolute_url',
            'created_date',
            'workspace'
        )


class SubtaskTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubtaskType
        fields = ('id', 'type')

class SubtaskPostInTaskSerializer(serializers.ModelSerializer):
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
    subtask_types = SubtaskTypeSerializer(many=True, required=False)
    next_subtask_temp_id = serializers.IntegerField(required=False, allow_null=True)  # Geçici ID alanı
    
    class Meta:
        model = Subtask
        fields = (
            "id",
            "job",
            'subtask_types',
            "subtask_creator",
            "task",
            "started_date",
            "deadline",
            "content",
            "subtask_files",
            "completed",
            "assigned_to",
            "subtask_checker",
            "subtask_types",
            "next_subtask_temp_id",
        )
        read_only_fields = ("task", )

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
        # if assigned_user and started_date and deadline:
        #     overlapping_subtasks = Subtask.objects.filter(
        #         assigned_to__user=assigned_user,  # Kullanıcının tüm Subtask'ları
        #         started_date__lt=deadline,       # Başlangıcı yeni Subtask'ın bitişinden önce
        #         deadline__gt=started_date        # Bitişi yeni Subtask'ın başlangıcından sonra
        #     ).exclude(id=self.instance.id if self.instance else None)  # Güncellemeler için mevcut Subtask hariç

        #     if overlapping_subtasks.exists():
        #         raise serializers.ValidationError({
        #             "non_field_errors": "Belirtilen zaman dilimi kullanıcının başka bir aktif dönemiyle çakışıyor."
        #         })
        return attrs

    def get_completed(self, obj):
        return obj.completed


class PlatformSpecificScheduleCreateSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False, read_only=True)
    
    class Meta:
        model = PlatformSpecificSchedule
        fields = ['id', 'platform', 'content_type', 'scheduled_date']


class HashtagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hashtag
        fields = ['id', 'name']


class MentionedUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = MentionedUser
        fields = ['id', 'username']


class PlatformSpecificScheduleMediaListSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlatformSpecificScheduleMedia
        fields = ['id', 'file']



class PlatformSpecificScheduleListSerializer(serializers.ModelSerializer):
    medias = PlatformSpecificScheduleMediaListSerializer(many=True, read_only=True)
    hashtags = HashtagSerializer(many=True, read_only=True)
    mentioned_users = MentionedUserSerializer(many=True, read_only=True)

    class Meta:
        model = PlatformSpecificSchedule
        fields = [
            'id', 'content_override', 'platform', 'content_type',
            'scheduled_date', 'published_date', 'status', 'medias',
            'first_comment', 'hashtags', 'mentioned_users',
            'retry_count', 'last_retry_attempt_at', 'error_message', 'publishing_task_id',
            # New platform-specific fields
            'title', 'description', 'tags_input', 'category', 'music', 'effects',
            'cover_image', 'thumbnail', 'duration', 'aspect_ratio', 'slides_count',
            'location', 'link'
        ]
        read_only_fields = ('published_date', 'last_retry_attempt_at')


class PostMediaListSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostMedia
        fields = ['id', 'file']


class PostSerializer(serializers.ModelSerializer):
    platform_schedules = PlatformSpecificScheduleListSerializer(many=True, read_only=True)
    medias = PostMediaListSerializer(many=True, read_only=True)

    class Meta:
        model = Post
        fields = [
            'id', 'user', 'planning_post', 'task', 'content', 'joint_post',
            'created_at', 'updated_at', 'is_recurring', 'recurrence_rule',
            'recurrence_end_date', 'platform_schedules', 'medias', 'scheduled_date'
        ]

class TaskListSerializer(serializers.ModelSerializer):
    assigned_members  = TaskAssignedMemberListSerializer(many=True)
    members_count = serializers.SerializerMethodField()
    subtasks_count = serializers.SerializerMethodField()
    planning_post = PlanningPostSerializer(read_only=True)
    task_files = serializers.SerializerMethodField()
    message_count = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    feedback_files = serializers.SerializerMethodField()
    status_history = TaskStatusHistorySerializer(many = True)
    post = PostSerializer(read_only=True)
 
    class Meta:
        model = Task
        fields = (
            'id',
            'title',
            'content',
            'assigned_members',
            'task_files',
            'status',
            'priority',
            'task_creator',
            'project',
            'completed_percent',
            'completed',
            'members_count',
            'subtasks_count',
            'get_absolute_url',
            'started',
            'deadline',
            'created_date',
            'client_accepted',
            'task_checker',
            'task_assigner',
            'planning_post',
            'message_count',
            'feedback_text',
            'feedback_files',
            'status_history',
            'rejected_reason',
            'is_social_media_task',
            'post'
        )

    @extend_schema_field(
        {
            'type': 'object',
            'properties': {
                'key': {'type': 'string'},
                'label': {'type': 'string'}
            }
        }
    )
    def get_status(self, obj):
        if obj.status:
            return {
                "key": obj.status,
                "label": obj.get_status_display()
            }
    
    def get_message_count(self, obj):
        return obj.task_messages.count()
    
       
    def get_members_count(self, obj):
        if obj.assigned_members:
            return obj.assigned_members.count()
        return 0
    
    def get_subtasks_count(self, obj):
        if obj.subtasks:
            return obj.subtasks.count()
        return 0
    
    def to_representation(self, instance):
        # Varsayılan serileştirilmiş veriyi al
        representation = super().to_representation(instance)
        # `project` alanını özelleştir
        if instance.project:
            representation['project'] = ProjectListSerializer(instance.project).data
        else:
            representation['project'] = None
        return representation
    
    def get_task_files(self, obj):
        return FileSerializer(obj.task_files, many=True, context={'request': self.context.get('request')}).data if obj.task_files else None
    
    def get_feedback_files(self, obj):
        return FileSerializer(obj.feedback_files, many=True, context={'request': self.context.get('request')}).data if obj.feedback_files else None
        
# class PlatformScheduleSerializer(serializers.Serializer):


class TaskPostSerializer(serializers.ModelSerializer):
    PRIORITY_CHOICES = [
        ('highest', 'Highest'),
        ('medium', 'Medium'),
        ('low', 'Low'),
        ('lowest', 'Lowest'),
    ]

    task_creator = serializers.PrimaryKeyRelatedField(read_only=True)
    assigned_members = serializers.SerializerMethodField()
    priority = serializers.ChoiceField(
        choices=PRIORITY_CHOICES,
        required=False,
        allow_null=True,
        help_text="Görevin öncelik seviyesi"
    )
    started = serializers.DateTimeField(
        required=False,
        help_text="Görevin başlangıç tarihi ve saati"
    )
    deadline = serializers.DateTimeField(
        required=False,
        help_text="Görevin bitiş tarihi ve saati"
    )
    task_files = serializers.ListField(
        child=Base64FileField(),
        required=False,
        allow_empty=True,
        write_only=True,
        help_text="Göreve ait dosyalar (base64 formatında)"
    )
    task_checker = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        required=False,
        help_text="Görevi kontrol edecek kullanıcı"
    )
    task_assigner = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        required=False,
        help_text="Görevi atayacak kullanıcı"
    )

    planning_post = serializers.PrimaryKeyRelatedField(
        queryset=PlanningPost.objects.all(),
        required=False,
        help_text="Planlama postu"
    )
    subtasks = SubtaskPostInTaskSerializer(
        many=True,
        required=False,
        help_text="Alt görevler"
    )
    
    # Social Media Task related fields
    platform_schedules = PlatformSpecificScheduleCreateSerializer(
        many=True,
        required=False,
        help_text="Sosyal medya platformları için planlamalar"
    )
    joint_post = serializers.BooleanField(
        required=False,
        help_text="Görev birlikli post"
    )

    class Meta:
        model = Task
        fields = (
            'id',
            'title',
            'content',
            'assigned_members',
            'task_files',
            'priority',
            'task_creator',
            'project',
            'completed_percent',
            'completed',
            'get_absolute_url',
            'started',
            'deadline',
            'created_date',
            'client_accepted',
            'task_checker',
            'task_assigner',
            'planning_post',
            'subtasks',
            'is_social_media_task',
            'joint_post',
            'platform_schedules'
        )

    @extend_schema_field(OpenApiTypes.OBJECT)
    def get_assigned_members(self, obj):
        return TaskAssignedMemberListSerializer(obj.assigned_members.all(), many=True).data

    def validate(self, attrs):
        request = self.context['request']
        if not self.instance:
            attrs['task_creator'] = request.user
        started = attrs.get('started', None)
        deadline = attrs.get('deadline', None)

        if self.instance:
            if started is None:
                started = self.instance.started
            if deadline is None:
                deadline = self.instance.deadline

        if started and deadline:
            if deadline <= started:
                raise serializers.ValidationError(
                    {"deadline": "Son tarih başlangıç tarihinden sonra olmalıdır."}
                )

        if started and started < timezone.now():
            raise serializers.ValidationError(
                {"started": "Başlangıç tarihi geçmişte olamaz."}
            )

        # Validate social media task related fields
        is_social_media_task = attrs.get('is_social_media_task', False)
        if is_social_media_task:
            platform_schedules = attrs.get('platform_schedules', [])
            # if not platform_schedules:
            #     raise serializers.ValidationError(
            #         {"platform_schedules": "Sosyal medya görevi için en az bir platform planlaması gereklidir."}
            #     )
            
            for schedule in platform_schedules:
                if not schedule.get('platform'):
                    raise serializers.ValidationError(
                        {"platform_schedules": "Her planlama için platform belirtilmelidir."}
                    )
                
                if not schedule.get('content_type'):
                    raise serializers.ValidationError(
                        {"platform_schedules": "Her planlama için içerik türü belirtilmelidir."}
                    )

        return attrs

    def create(self, validated_data):
        platforms_data = validated_data.pop('platforms', [])
        task_creator = validated_data.pop('task_creator')
        files = validated_data.pop('task_files', None)
        subtask_data_list = validated_data.pop('subtasks', None)
        task_assigner = validated_data.pop('task_assigner', None)
        task_checker = validated_data.pop('task_checker', None)

        # Social media task related data
        is_social_media_task = validated_data.get('is_social_media_task', False)
        joint_post = validated_data.get('joint_post', False)
        platform_schedules_data = validated_data.pop('platform_schedules', [])

        # Eğer started ve deadline değerleri yoksa ve subtask'lar varsa
        if not validated_data.get('started') and not validated_data.get('deadline') and subtask_data_list:
            sorted_subtasks = sorted(subtask_data_list, key=lambda x: x.get('started_date'))
            if sorted_subtasks:
                validated_data['started'] = sorted_subtasks[0].get('started_date')
                validated_data['deadline'] = sorted_subtasks[-1].get('deadline')

        task = Task.objects.create(**validated_data, task_creator=task_creator, task_checker=task_checker)

        if task_assigner:
            TaskAssignedMember.objects.create(
                user=task_assigner,
                role=MembershipStatus.Member,
                task=task,
            )

        content_type = ContentType.objects.get_for_model(Task)
        for file_data in files:
            file = File.objects.create(
                content_type=content_type,
                object_id=task.pk,
                file=file_data,
                user=self.context['request'].user
            )
            task.task_files.add(file)

        for platform_data in platforms_data:
            Platform.objects.create(task=task, **platform_data)

        TaskAssignedMember.objects.create(
            user=task_creator,
            role=MembershipStatus.Admin,
            task=task,
        )

        # Create social media related objects if it's a social media task
        if is_social_media_task:
            # Create Post with minimal information
            post = Post.objects.create(
                # user=task_creator,
                task=task,
                joint_post=joint_post  # Default value
            )

            # Create platform schedules
            for schedule_data in platform_schedules_data:
                PlatformSpecificSchedule.objects.create(
                    post=post,
                    platform=schedule_data.get('platform'),
                    content_type=schedule_data.get('content_type'),
                    scheduled_date=schedule_data.get('scheduled_date'),
                    status='draft'
                )

        if subtask_data_list:
            temp_subtask_map = {}
            created_subtasks = []

            request = self.context['request']

            for index, subtask_data in enumerate(subtask_data_list):
                files = subtask_data.pop('subtask_files', [])
                next_temp_id = subtask_data.pop('next_subtask_temp_id', None)
                assigned_user = subtask_data.pop('assigned_to', None)
                subtask_types = subtask_data.pop('subtask_types', [])
                if assigned_user:
                    task_member, _ = TaskAssignedMember.objects.get_or_create(
                        user=assigned_user,
                        task=task
                    )
                    subtask_data['assigned_to'] = task_member
                

                subtask = Subtask.objects.create(**subtask_data, task=task)

                if subtask_types:
                    for subtask_type_data in subtask_types:
                        subtask_type = SubtaskType.objects.create(
                            subtask=subtask,
                            **subtask_type_data
                        )
                        subtask.subtask_types.add(subtask_type)


                if files:
                    content_type = ContentType.objects.get_for_model(Subtask)
                    for file_data in files:
                        file = File.objects.create(
                            content_type=content_type,
                            object_id=subtask.id,
                            file=file_data,
                            user=request.user
                        )
                        subtask.subtask_files.add(file)

                temp_subtask_map[index] = subtask
                created_subtasks.append((subtask, next_temp_id))

            for subtask, next_temp_id in created_subtasks:
                if next_temp_id is not None and next_temp_id in temp_subtask_map:
                    subtask.next_subtask = temp_subtask_map[next_temp_id]
                    subtask.save()

        return task

    



 
class TaskCompletedSerializer(TaskListSerializer):

    def update(self, instance, validated_data):
        if instance.subtasks.count() == 0:
            if instance.completed:
                validated_data['completed'] = False
            else:
                validated_data['completed'] = True
        else:
            if all(subtask.completed for subtask in instance.subtasks.all()):
                validated_data['completed'] = True
            else:
                validated_data['completed'] = False

        return super().update(instance, validated_data)
    

class TaskRejectSerializer(serializers.ModelSerializer):
    started_date = serializers.DateTimeField(required=True)
    deadline = serializers.DateTimeField(required=True)
    rejected_reason = serializers.CharField(required=True, help_text="The reason why the task is rejected.")

    class Meta:
        model = Task
        fields = ['started_date', 'deadline', 'rejected_reason']

    def validate(self, attrs):
        if self.instance and self.instance.task_status != 'completed':
            raise serializers.ValidationError({
                'task_status': 'Task must be completed before rejection'
            })
        return attrs

class TaskCompleteSerializer(serializers.ModelSerializer):
    feedback_text = serializers.CharField(allow_blank=True, required=False)
    feedback_files = serializers.ListField(
        child=Base64FileField(), required=False
    )

    class Meta:
        model = Task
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


class PlatformSpecificScheduleMediaUpdateSerializer(serializers.ModelSerializer):
    file = Base64FileField()
    
    class Meta:
        model = PlatformSpecificScheduleMedia
        fields = ['id', 'file']


class PlatformSpecificScheduleUpdateSerializer(serializers.ModelSerializer):
    medias = PlatformSpecificScheduleMediaUpdateSerializer(many=True, required=False)
    
    class Meta:
        model = PlatformSpecificSchedule
        fields = ['id', 'platform', 'content_type', 'content_override', 'medias']


class PostMediaUpdateSerializer(serializers.ModelSerializer):
    file = Base64FileField()
    
    class Meta:
        model = PostMedia
        fields = ['id', 'file']
        read_only_fields = ['id', 'post']


class PostUpdateSerializer(serializers.ModelSerializer):
    medias = PostMediaUpdateSerializer(many=True, required=False)
    platform_schedules = PlatformSpecificScheduleUpdateSerializer(many=True, required=False)
    
    class Meta:
        model = Post
        fields = ['id', 'content', 'joint_post', 'medias', 'platform_schedules']

class SocialMediaTaskCompletionSerializer(serializers.ModelSerializer):
    post = PostUpdateSerializer(required=False)

    class Meta:
        model = Task
        fields = ['id', 'title', 'status', 'completed', 'is_social_media_task', 'post']
        read_only_fields = ['id', 'title', 'status', 'completed', 'is_social_media_task']

    def update(self, instance, validated_data):
        post_data = validated_data.pop('post', None)
        if post_data:
            post = instance.post
            post.content = post_data.get('content', post.content)
            post.joint_post = post_data.get('joint_post', post.joint_post)
            post.save()

            medias_data = post_data.get('medias', [])
            post.medias.all().delete()
            for media_data in medias_data:
                PostMedia.objects.create(post=post, file=media_data['file'])

            platform_schedules_data = post_data.get('platform_schedules', [])
            for schedule_data in platform_schedules_data:
                schedule = post.platform_schedules.filter(platform=schedule_data['platform'], content_type=schedule_data['content_type']).first()
                schedule.content_override = schedule_data['content_override']
                schedule.save()

                medias_data = schedule_data.get('medias', [])
                schedule.medias.all().delete()
                for media_data in medias_data:
                    PlatformSpecificScheduleMedia.objects.create(platform_specific_schedule=schedule, file=media_data['file'])

        # instance.completed = validated_data.get('completed', instance.completed)
        instance.save()

        return instance