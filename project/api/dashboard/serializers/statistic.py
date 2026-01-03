from rest_framework import serializers
from django.contrib.auth import get_user_model 


from apps.workspace.models import Subtask, TaskAssignedMember

User = get_user_model()



class DashboardStatisticSerializer(serializers.ModelSerializer):
    total_subtask_count = serializers.SerializerMethodField() 
    not_started_subtask_count = serializers.SerializerMethodField()
    in_progress_subtask_count = serializers.SerializerMethodField()
    finished_subtask_count = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            'total_subtask_count',
            'not_started_subtask_count',
            'in_progress_subtask_count',
            'finished_subtask_count'
        )

    def get_total_subtask_count(self, obj):
        assigned_memberships = TaskAssignedMember.objects.filter(user=obj)
        subtasks = Subtask.objects.filter(
            assigned_to__in=assigned_memberships,
        ).count()
        # Kullanıcıya atanmış görevlerin sayısını hesapla
        return subtasks

    def get_not_started_subtask_count(self, obj):
        assigned_memberships = TaskAssignedMember.objects.filter(user=obj)
        subtasks = Subtask.objects.filter(
            assigned_to__in=assigned_memberships,
            subtask_status__in = ('pending', 'must_be_done', 'must_be_done_again')
        ).count()
        return subtasks

    def get_in_progress_subtask_count(self, obj):
        assigned_memberships = TaskAssignedMember.objects.filter(user=obj)
        subtasks = Subtask.objects.filter(
            assigned_to__in=assigned_memberships,
            subtask_status__in = ('in_progress', 'completed')
        ).count()
        return subtasks

    def get_finished_subtask_count(self, obj):
        assigned_memberships = TaskAssignedMember.objects.filter(user=obj)
        subtasks = Subtask.objects.filter(
            assigned_to__in=assigned_memberships,
            subtask_status = 'accepted'
        ).count()
        return subtasks