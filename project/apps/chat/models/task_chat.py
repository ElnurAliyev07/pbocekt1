from django.db import models

from apps.workspace.models import Task

from django.contrib.auth import get_user_model

User = get_user_model()

class TaskMessage(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='task_messages', null=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='task_messages')
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}: {self.message[:20]}"


    class Meta:
        verbose_name = 'Task Message'
        verbose_name_plural = 'Task Messages'