from django.db import models
from django.contrib.auth import get_user_model

from utils.models.base_model import BaseModel
from .task import Task
from .membership_status import MembershipStatus

User = get_user_model()

class TaskAssignedMember(BaseModel):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='assigned_members',
        verbose_name='İstifadəçi'
    )
    role = models.CharField(
        'Tutduğu rol',
        max_length=20,
        choices=MembershipStatus.choices,
        default=MembershipStatus.Member,
    )
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name='assigned_members',
        verbose_name='Task'
    )

    class Meta:
        verbose_name = 'Tapşırıq icraçısı'
        verbose_name_plural = 'Tapşırıq icraçıları'
        unique_together = ('user', 'task')

    def __str__(self) -> str:
        return f'{self.task} => {self.role} => {self.user}'