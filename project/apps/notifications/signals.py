from django.db.models.signals import post_save, m2m_changed
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

from apps.workspace.models import Workspace, WorkspaceProject, Task, Subtask
# from apps.documents.models import Document
# from apps.vacancy.models import Vacancy
# from apps.freelancer.models import Freelancer
# from apps.wallet.models import Transaction

from .services import create_notification, create_bulk_notifications
from .models import NotificationType, NotificationSetting

User = get_user_model()

from .utils import should_notify_user

# Workspace notifications
# @receiver(post_save, sender=Workspace)
# def workspace_notification(sender, instance, created, **kwargs):
#     """Send notifications when a workspace is created or updated"""
#     if created:
#         # Notify all members about the new workspace
#         workspace_users = instance.workspace_members.all()
#         owner = instance.creator
#         for user in workspace_users:
#             if should_notify_user(user, NotificationType.WORKSPACE_CREATED):
                
#                 create_notification(
#                     recipient=user,
#                     notification_type_code=NotificationType.WORKSPACE_CREATED,
#                     title=_("New Workspace Created"),
#                     message=_("You've been added to workspace '{}'").format(instance.name),
#                     sender=owner,
#                     workspace=instance,
#                     content_object=instance,
#                     url=f"/workspaces/{instance.id}/"
#                 )
#     else:
#         # Notify all members about the workspace update
#         workspace_users = instance.workspace_members.all()
        
#         for user in workspace_users:
#             if should_notify_user(user, NotificationType.WORKSPACE_UPDATED):
#                 create_notification(
#                     recipient=user,
#                     notification_type_code=NotificationType.WORKSPACE_UPDATED,
#                     title=_("Workspace Updated"),
#                     message=_("The workspace '{}' has been updated").format(instance.name),
#                     sender=instance.creator,
#                     workspace=instance,
#                     content_object=instance,
#                     url=f"/workspaces/{instance.id}/"
#                 )


# # Project notifications
# @receiver(post_save, sender=Project)
# def project_notification(sender, instance, created, **kwargs):
#     """Send notifications when a project is created or updated"""
#     if created:
#         # Notify all workspace members about the new project
#         workspace_users = instance.workspace.users.all()
        
#         for user in workspace_users:
#             if user != instance.owner and should_notify_user(user, NotificationType.PROJECT_CREATED):
#                 create_notification(
#                     recipient=user,
#                     notification_type_code=NotificationType.PROJECT_CREATED,
#                     title=_("New Project Created"),
#                     message=_("A new project '{}' has been created in workspace '{}'").format(
#                         instance.name, instance.workspace.name),
#                     sender=instance.owner,
#                     workspace=instance.workspace,
#                     content_object=instance,
#                     url=f"/workspaces/{instance.workspace.id}/projects/{instance.id}/"
#                 )
#     else:
#         # Notify project members about the project update
#         if hasattr(instance, 'members'):
#             project_members = instance.members.all()
            
#             for user in project_members:
#                 if user != instance.owner and should_notify_user(user, NotificationType.PROJECT_UPDATED):
#                     create_notification(
#                         recipient=user,
#                         notification_type_code=NotificationType.PROJECT_UPDATED,
#                         title=_("Project Updated"),
#                         message=_("The project '{}' has been updated").format(instance.name),
#                         sender=instance.owner,
#                         workspace=instance.workspace,
#                         content_object=instance,
#                         url=f"/workspaces/{instance.workspace.id}/projects/{instance.id}/"
#                     )


# # Task notifications
# @receiver(post_save, sender=Task)
# def task_notification(sender, instance, created, **kwargs):
#     """Send notifications when a task is created, updated or assigned"""
#     if created:
#         # Notify project members about the new task
#         if hasattr(instance.project, 'members'):
#             project_members = instance.project.members.all()
            
#             for user in project_members:
#                 if user != instance.created_by and should_notify_user(user, NotificationType.TASK_CREATED):
#                     create_notification(
#                         recipient=user,
#                         notification_type_code=NotificationType.TASK_CREATED,
#                         title=_("New Task Created"),
#                         message=_("A new task '{}' has been created in project '{}'").format(
#                             instance.title, instance.project.name),
#                         sender=instance.created_by,
#                         workspace=instance.project.workspace,
#                         content_object=instance,
#                         url=f"/workspaces/{instance.project.workspace.id}/projects/{instance.project.id}/tasks/{instance.id}/"
#                     )
#     else:
#         # Check if the assigned_to field has changed
#         if instance.tracker.has_changed('assigned_to_id') and instance.assigned_to:
#             if should_notify_user(instance.assigned_to, NotificationType.TASK_ASSIGNED):
#                 create_notification(
#                     recipient=instance.assigned_to,
#                     notification_type_code=NotificationType.TASK_ASSIGNED,
#                     title=_("Task Assigned to You"),
#                     message=_("You have been assigned to task '{}'").format(instance.title),
#                     sender=instance.created_by,
#                     workspace=instance.project.workspace,
#                     content_object=instance,
#                     url=f"/workspaces/{instance.project.workspace.id}/projects/{instance.project.id}/tasks/{instance.id}/"
#                 )
        
#         # Notify the assigned user and project members about task updates
#         if instance.assigned_to and should_notify_user(instance.assigned_to, NotificationType.TASK_UPDATED):
#             create_notification(
#                 recipient=instance.assigned_to,
#                 notification_type_code=NotificationType.TASK_UPDATED,
#                 title=_("Task Updated"),
#                 message=_("The task '{}' has been updated").format(instance.title),
#                 sender=instance.created_by,
#                 workspace=instance.project.workspace,
#                 content_object=instance,
#                 url=f"/workspaces/{instance.project.workspace.id}/projects/{instance.project.id}/tasks/{instance.id}/"
#             )


# # SubTask notifications
# @receiver(post_save, sender=SubTask)
# def subtask_notification(sender, instance, created, **kwargs):
#     """Send notifications when a subtask is created or updated"""
#     if created:
#         # Notify task assignee about the new subtask
#         if instance.task.assigned_to and should_notify_user(instance.task.assigned_to, NotificationType.SUBTASK_CREATED):
#             create_notification(
#                 recipient=instance.task.assigned_to,
#                 notification_type_code=NotificationType.SUBTASK_CREATED,
#                 title=_("New Subtask Created"),
#                 message=_("A new subtask has been created for task '{}'").format(instance.task.title),
#                 sender=instance.created_by,
#                 workspace=instance.task.project.workspace,
#                 content_object=instance,
#                 url=f"/workspaces/{instance.task.project.workspace.id}/projects/{instance.task.project.id}/tasks/{instance.task.id}/"
#             )
#     else:
#         # Notify task assignee about subtask updates
#         if instance.task.assigned_to and should_notify_user(instance.task.assigned_to, NotificationType.SUBTASK_UPDATED):
#             create_notification(
#                 recipient=instance.task.assigned_to,
#                 notification_type_code=NotificationType.SUBTASK_UPDATED,
#                 title=_("Subtask Updated"),
#                 message=_("A subtask has been updated for task '{}'").format(instance.task.title),
#                 sender=instance.created_by,
#                 workspace=instance.task.project.workspace,
#                 content_object=instance,
#                 url=f"/workspaces/{instance.task.project.workspace.id}/projects/{instance.task.project.id}/tasks/{instance.task.id}/"
#             )


# # Comment notifications
# @receiver(post_save, sender=Comment)
# def comment_notification(sender, instance, created, **kwargs):
#     """Send notifications when a comment is added"""
#     if created and hasattr(instance, 'content_object'):
#         # Get the object being commented on (e.g., task, project)
#         content_object = instance.content_object
        
#         # Get users to notify based on the content object type
#         users_to_notify = []
#         url = ""
        
#         if hasattr(content_object, 'assigned_to') and content_object.assigned_to:
#             # It's probably a task
#             users_to_notify.append(content_object.assigned_to)
#             url = f"/workspaces/{content_object.project.workspace.id}/projects/{content_object.project.id}/tasks/{content_object.id}/"
        
#         # Add creator of the content object if available
#         if hasattr(content_object, 'created_by') and content_object.created_by:
#             if content_object.created_by not in users_to_notify:
#                 users_to_notify.append(content_object.created_by)
        
#         # Notify users
#         for user in users_to_notify:
#             if user != instance.user and should_notify_user(user, NotificationType.COMMENT_ADDED):
#                 create_notification(
#                     recipient=user,
#                     notification_type_code=NotificationType.COMMENT_ADDED,
#                     title=_("New Comment"),
#                     message=_("{} commented: {}").format(instance.user.get_full_name(), instance.text[:50]),
#                     sender=instance.user,
#                     workspace=content_object.project.workspace if hasattr(content_object, 'project') else None,
#                     content_object=instance,
#                     url=url
#                 )


# # Handle mention notifications
# def handle_mentions(sender, instance, **kwargs):
#     """Process text for @username mentions and notify mentioned users"""
#     from django.contrib.auth import get_user_model
#     import re
    
#     User = get_user_model()
#     text = instance.text if hasattr(instance, 'text') else instance.description
    
#     if not text:
#         return
        
#     # Find all @username mentions
#     mentioned_usernames = re.findall(r'@(\w+)', text)
    
#     for username in mentioned_usernames:
#         try:
#             user = User.objects.get(username=username)
            
#             # Don't notify the user if they mentioned themselves
#             if hasattr(instance, 'user') and instance.user == user:
#                 continue
                
#             if hasattr(instance, 'created_by') and instance.created_by == user:
#                 continue
                
#             # Create mention notification
#             if should_notify_user(user, NotificationType.MENTION):
#                 # Determine the appropriate URL based on instance type
#                 url = ""
#                 workspace = None
                
#                 if hasattr(instance, 'project') and instance.project:
#                     workspace = instance.project.workspace
#                     if hasattr(instance, 'id'):
#                         url = f"/workspaces/{workspace.id}/projects/{instance.project.id}/tasks/{instance.id}/"
                
#                 create_notification(
#                     recipient=user,
#                     notification_type_code=NotificationType.MENTION,
#                     title=_("You were mentioned"),
#                     message=_("You were mentioned in a comment or task"),
#                     sender=instance.user if hasattr(instance, 'user') else instance.created_by,
#                     workspace=workspace,
#                     content_object=instance,
#                     url=url
#                 )
#         except User.DoesNotExist:
#             pass


# # Connect mention handler to models that can contain mentions
# post_save.connect(handle_mentions, sender=Task)
# post_save.connect(handle_mentions, sender=Comment)


# # Document notifications
# @receiver(post_save, sender=Document)
# def document_notification(sender, instance, created, **kwargs):
#     """Send notifications when a document is shared"""
#     if not created and instance.tracker.has_changed('shared_with'):
#         # Get newly added users
#         if instance.shared_with:
#             for user in instance.shared_with.all():
#                 if user != instance.owner and should_notify_user(user, NotificationType.DOCUMENT_SHARED):
#                     create_notification(
#                         recipient=user,
#                         notification_type_code=NotificationType.DOCUMENT_SHARED,
#                         title=_("Document Shared With You"),
#                         message=_("{} has shared a document '{}' with you").format(
#                             instance.owner.get_full_name(), instance.title),
#                         sender=instance.owner,
#                         workspace=instance.workspace if hasattr(instance, 'workspace') else None,
#                         content_object=instance,
#                         url=f"/documents/{instance.id}/"
#                     )


# # Vacancy notifications
# @receiver(post_save, sender=Vacancy)
# def vacancy_notification(sender, instance, created, **kwargs):
#     """Send notifications when a new vacancy is created"""
#     if created:
#         # Notify all workspace members about the new vacancy
#         workspace_users = instance.workspace.users.all() if hasattr(instance, 'workspace') else []
        
#         for user in workspace_users:
#             if user != instance.created_by and should_notify_user(user, NotificationType.VACANCY_CREATED):
#                 create_notification(
#                     recipient=user,
#                     notification_type_code=NotificationType.VACANCY_CREATED,
#                     title=_("New Vacancy Posted"),
#                     message=_("A new vacancy '{}' has been posted").format(instance.title),
#                     sender=instance.created_by,
#                     workspace=instance.workspace if hasattr(instance, 'workspace') else None,
#                     content_object=instance,
#                     url=f"/vacancies/{instance.id}/"
#                 )


# # Freelancer notifications
# @receiver(post_save, sender=Freelancer)
# def freelancer_notification(sender, instance, created, **kwargs):
#     """Send notifications when a freelancer is hired"""
#     if not created and instance.tracker.has_changed('status') and instance.status == 'hired':
#         # Notify workspace members about hiring
#         workspace_users = instance.workspace.users.all() if hasattr(instance, 'workspace') else []
        
#         for user in workspace_users:
#             if should_notify_user(user, NotificationType.FREELANCER_HIRED):
#                 create_notification(
#                     recipient=user,
#                     notification_type_code=NotificationType.FREELANCER_HIRED,
#                     title=_("Freelancer Hired"),
#                     message=_("A new freelancer '{}' has been hired").format(instance.user.get_full_name()),
#                     sender=instance.hired_by if hasattr(instance, 'hired_by') else None,
#                     workspace=instance.workspace if hasattr(instance, 'workspace') else None,
#                     content_object=instance,
#                     url=f"/freelancers/{instance.id}/"
#                 )


# # Payment notifications
# @receiver(post_save, sender=Transaction)
# def payment_notification(sender, instance, created, **kwargs):
#     """Send notifications when a payment is received"""
#     if created and instance.transaction_type == 'payment' and instance.status == 'completed':
#         if should_notify_user(instance.user, NotificationType.PAYMENT_RECEIVED):
#             create_notification(
#                 recipient=instance.user,
#                 notification_type_code=NotificationType.PAYMENT_RECEIVED,
#                 title=_("Payment Received"),
#                 message=_("You have received a payment of {}").format(instance.amount),
#                 sender=None,
#                 content_object=instance,
#                 url=f"/wallet/transactions/{instance.id}/"
#             )
