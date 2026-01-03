from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field

from apps.workspace.models import Planning, PlanningPost, PlanningPostPlatformIntent, PlanningPostType, PlanningPostAssigner, Task

from api.user.serializers import UserListSerializer
from api.dashboard.serializers.project import ProjectListSerializer
from api.dashboard.serializers.profession import ProfessionSerializer

from api.dashboard.serializers.social_account import SocialAccountSerializer
from apps.workspace.models import WorkspaceProject



class PlanningPostTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlanningPostType
        fields = '__all__'

class PlanningPostPlatformIntentSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlanningPostPlatformIntent
        fields = ( 'platform', 'content_type', 'scheduled_date')


class PlanningPostStatusSerializer(serializers.Serializer):
    value = serializers.CharField()
    label = serializers.CharField()

class PlanningPostAssignerSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer()
    user = UserListSerializer()
    class Meta:
        model = PlanningPostAssigner
        fields = '__all__'


class PlanningPostAssignerInputSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlanningPostAssigner
        fields = '__all__'
        



class PlanningPostSerializer(serializers.ModelSerializer):
    planning_post_assigners = PlanningPostAssignerSerializer(many = True)
    
    type = PlanningPostTypeSerializer(read_only=True)
    is_reserved = serializers.SerializerMethodField()
    task = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    platform_intents = PlanningPostPlatformIntentSerializer(many = True)

    
    class Meta:
        model = PlanningPost
        fields = '__all__'
        
    def get_is_reserved(self, obj):
        return obj.is_reserved

    @extend_schema_field(
        {
            'type': 'object',
            'properties': {
                'key': {'type': 'string'},  # veya 'integer', modelinize bağlı
                'label': {'type': 'string'}
            }
        }
    )
    def get_status(self, obj):
        return {
            'key': obj.status,
            'label': obj.get_status_display()
        }
    

    def get_task(self, obj):
        task = Task.objects.filter(planning_post = obj).first()
        return task.pk if task else None
    
 

class PlanningPostInputSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlanningPost
        fields = '__all__'
    

class PlanningProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkspaceProject
        fields = '__all__'
    
        
class PlanningSerializer(serializers.ModelSerializer):
    customer = UserListSerializer()
    controller = UserListSerializer()
    # planning_posts = PlanningPostSerializer(read_only = True, many = True)
    social_accounts = SocialAccountSerializer(many = True)
    project = PlanningProjectSerializer()
    
    class Meta:
        model = Planning
        fields = '__all__'
        
        
        
class PlanningInputSerializer(serializers.ModelSerializer):
    class Meta:
        model = Planning
        fields = '__all__'
        

class PlanningListSerializer(serializers.ModelSerializer):
    project = PlanningProjectSerializer()
    
    class Meta:
        model = Planning
        fields = ('id', 'project')


class PlanningPostListSerializer(serializers.ModelSerializer):
    planning_post_assigners = PlanningPostAssignerSerializer(many = True)
    planning = PlanningListSerializer(read_only = True)
    type = PlanningPostTypeSerializer(read_only=True)
    is_reserved = serializers.SerializerMethodField()
    task = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    platform_intents = PlanningPostPlatformIntentSerializer(many = True)

    
    class Meta:
        model = PlanningPost
        fields = '__all__'
        
    def get_is_reserved(self, obj):
        return obj.is_reserved

    @extend_schema_field(
        {
            'type': 'object',
            'properties': {
                'key': {'type': 'string'},  # veya 'integer', modelinize bağlı
                'label': {'type': 'string'}
            }
        }
    )
    def get_status(self, obj):
        return {
            'key': obj.status,
            'label': obj.get_status_display()
        }
    

    def get_task(self, obj):
        task = Task.objects.filter(planning_post = obj).first()
        return task.pk if task else None
    