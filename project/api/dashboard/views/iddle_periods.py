from rest_framework.generics import RetrieveAPIView
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from datetime import datetime
from django.utils import timezone
from apps.workspace.models import Subtask, TaskAssignedMember

User = get_user_model()

class UserIdlePeriodsView(RetrieveAPIView):
# class UserActivePeriodsView(RetrieveAPIView):
    """
    Kullanıcının dolu olduğu zaman dilimlerini döner.
    """
    queryset = User.objects.all()

    def retrieve(self, request, *args, **kwargs):
        user = self.get_object()  # URL'deki `pk` değerine göre kullanıcıyı getirir
        active_periods = self.get_user_active_periods(user)

        return Response({
            "user": user.username,
            "active_periods": active_periods,
        })

    def get_user_active_periods(self, user):
        """
        Kullanıcının dolu olduğu zaman dilimlerini hesaplar ve ilgili görev bilgilerini ekler.
        Sadece şu andan sonraki aktif zaman dilimlerini döner.
        """
        # Kullanıcıya atanmış subtasks'i getirmek için TaskAssignedMember ile ilişkilendirilmiş subtasks filtreleniyor.
        assigned_memberships = TaskAssignedMember.objects.filter(user=user)
        subtasks = Subtask.objects.filter(assigned_to__in=assigned_memberships, started_date__gte=timezone.now()).order_by('started_date')

        if not subtasks.exists():
            return []

        # Kullanıcının çalıştığı zaman dilimlerini oluştur
        active_periods = []
        for subtask in subtasks:
            # Şu andan sonrasını dahil et
            if subtask.deadline >= timezone.now():
                active_periods.append({
                    "task": subtask.task.title,  # Task adı
                    "subtask": subtask.job,     # Subtask açıklaması
                    "start": subtask.started_date,
                    "end": subtask.deadline
                })

        return active_periods