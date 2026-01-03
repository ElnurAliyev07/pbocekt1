from django.urls import path, include

from rest_framework.routers import DefaultRouter

from .views.statistic import DashboardStatisticAPIView

from .views.workspace import WorkspaceListCreateAPIView, WorkspaceRetrieveUpdateDestroyAPIView
from .views.workspace_member import WorkspaceMemberListView, WorkspaceSendInvitationView, WorkspaceAcceptInvitationView, WorkspaceAcceptInvitationByIDView, WorkspaceInvitationDetailView, WorkspaceMemberListUpdateDeleteView
from .views.planning import PlanningListCreateAPIView, PlanningPostListCreateAPIView, PlanningPostTypeListAPIView, PlanningPostAssignerUpdateDeleteAPIView, PlanningPostUpdateDeleteAPIView, PlanningPostStatusListAPIView, PlanningRetrieveUpdateDestroyAPIView, SocialAccountDeleteAPIView, InstagramSocialAccountCreateAPIView
from .views.nested_planning import PlanningBulkCreateAPIView, PlanningBulkEditAPIView
from .views.project import ProjectListCreateAPIView, ProjectRetrieveUpdateDestroyAPIView
from .views.project_member import ProjectMemberListView, ProjectMemberListUpdateDeleteView, ProjectSendInvitationView, ProjectInvitationDetailView, ProjectAcceptInvitationView
from .views.task import TaskListCreateAPIView, TaskCompletedAPIView, TaskRetriveUpdateDestroyAPIView, TaskStartAPIView, TaskCompleteAPIView, TaskAcceptAPIView, TaskRejectAPIView, TaskResultUpdateAPIView, TaskCancelledAPIView, SocialMediaTaskCompleteAPIView, SocialMediaTaskResultUpdateAPIView
from .views.subtask import SubtaskListCreateAPIView, SubtaskRetrieveUpdateDestroyAPIView, SubtaskAcceptAPIView, SubtaskBulkCreateView, SubtaskStartAPIView, SubtaskCompleteAPIView, SubtaskAcceptAPIView, SubtaskRejectAPIView, SubtaskResultUpdateAPIView
from .views.workspace_category import WorkspaceCategoryListAPIView
from .views.workspace_status import WorkspaceStatusListView
from .views.membership_status import MembershipStatusListView
from .views.platform import PlatformListAPIView
from .views.profession import ProfessionListAPIView

from .views.iddle_periods import UserIdlePeriodsView

urlpatterns = [

    path('statistic/', DashboardStatisticAPIView.as_view(), name = 'dashboard-statistic-api'),

    # path('workspaces/invitations/', WorkspaceInvitationCreateView.as_view(), name='workspace-invitation'),
    path('workspaces/', WorkspaceListCreateAPIView.as_view(), name='workspace-list-api'),
    path('workspaces/categories/', WorkspaceCategoryListAPIView.as_view(), name='workspace-category-list-api'),
    path('workspaces/status/', WorkspaceStatusListView.as_view(), name='workspace-status-list'),
    
    path('workspaces/invitations/<uuid:token>/', WorkspaceInvitationDetailView.as_view(), name='invitation-detail-api'),
    path('workspaces/send-invitation/', WorkspaceSendInvitationView.as_view(), name='send-invitation'),
    path('workspaces/accept-or-reject-invitation/<uuid:token>/', WorkspaceAcceptInvitationView.as_view(), name='accept-invitation'),
    path('workspaces/accept-or-reject-invitation-by-id/<int:id>/', WorkspaceAcceptInvitationByIDView.as_view(), name='accept-invitation-id'),
   
    path('workspaces/members/<int:pk>/', WorkspaceMemberListUpdateDeleteView.as_view(), name='workspace-member-update-destroy'),
   
    path('workspaces/<slug:slug>/', WorkspaceRetrieveUpdateDestroyAPIView.as_view(), name='workspace-update-destroy'),
    path('workspaces/<slug:slug>/members/', WorkspaceMemberListView.as_view(), name='workspace-member-list'),
    
    path('plannings/', PlanningListCreateAPIView.as_view(), name='workspace-plannings'),
    path('plannings/bulk-create/', PlanningBulkCreateAPIView.as_view(), name='workspace-bulk-planning-create'),
    path('planning/bulk-edit/<int:pk>/', PlanningBulkEditAPIView.as_view(), name='workspace-planning-bulk-edit'),

    # path('plannings/platform/', PlanningPlatformCreateAPIView.as_view(), name='workspace-planNing-platform'),
    # path('plannings/platform/<int:pk>/', PlanningPlatformUpdateDeleteAPIView.as_view(), name='workspace-planNing-platform-detail'),
    path('plannings/social-account/add-instagram-account/', InstagramSocialAccountCreateAPIView.as_view(), name='instagram-account-add-planning'),
    path('plannings/social-account/<int:pk>/remove-planning/', SocialAccountDeleteAPIView.as_view(), name='social-account-remove-planning'),

    path('plannings/posts/', PlanningPostListCreateAPIView.as_view(), name='workspace-planning-post'),
    path('plannings/posts/<int:pk>/', PlanningPostUpdateDeleteAPIView.as_view(), name='workspace-planning-post-detail'),
    path('plannings/post-types/', PlanningPostTypeListAPIView.as_view(), name='workspace-planning-post-types'),
    path('plannings/post-statuses/', PlanningPostStatusListAPIView.as_view(), name='workspace-planning-post-statuses'),
    path('plannings/assigners/<int:pk>/', PlanningPostAssignerUpdateDeleteAPIView.as_view(), name='workspace-planning-post-assigners'),
    path('plannings/<int:pk>/', PlanningRetrieveUpdateDestroyAPIView.as_view(), name='workspace-planNing-detail'),
    
    
    path('projects/', ProjectListCreateAPIView.as_view(), name='workspace-projects'),
    
    path('projects/invitations/<uuid:token>/', ProjectInvitationDetailView.as_view(), name='invitation-project-detail-api'),
    path('projects/send-invitation/', ProjectSendInvitationView.as_view(), name='send-project-invitation'),
    path('projects/accept-or-reject-invitation/<uuid:token>/', ProjectAcceptInvitationView.as_view(), name='accept-project-invitation'),
   
    path('projects/members/<int:pk>/', ProjectMemberListUpdateDeleteView.as_view(), name='project-member-update-destroy'),
   
    path('projects/<slug:slug>/', ProjectRetrieveUpdateDestroyAPIView.as_view(), name='workspace-projects-update-destroy'),
    path('projects/<slug:slug>/members/', ProjectMemberListView.as_view(), name='project-member-list'),


    path('tasks/', TaskListCreateAPIView.as_view(), name="tasks"),
    path('tasks/<int:pk>/', TaskRetriveUpdateDestroyAPIView.as_view(), name="task-update-destroy"),
    path('tasks/<int:pk>/start/', TaskStartAPIView.as_view(), name="task-start"),
    path('tasks/<int:pk>/complete/', TaskCompleteAPIView.as_view(), name='task-complete'),
    path('tasks/<int:pk>/social-media-complete/', SocialMediaTaskCompleteAPIView.as_view(), name='task-social-media-complete'),
    path('tasks/<int:pk>/accept/', TaskAcceptAPIView.as_view(), name='task-accept'),
    path('tasks/<int:pk>/reject/', TaskRejectAPIView.as_view(), name='task-reject'),
    path('tasks/<int:pk>/result-edit/', TaskResultUpdateAPIView.as_view(), name='task-result-update'),
    path('tasks/<int:pk>/social-media-result-edit/', SocialMediaTaskResultUpdateAPIView.as_view(), name='task-social-media-result-update'),
    path('tasks/<int:pk>/cancel/', TaskCancelledAPIView.as_view(), name='task-cancel'),
    path('tasks/completed/<int:pk>/', TaskCompletedAPIView.as_view(), name="task-completed"),

    path('subtasks/', SubtaskListCreateAPIView.as_view(), name='subtasks'),
    path('subtasks/bulk-create/', SubtaskBulkCreateView.as_view(), name='subtask-bulk-create'),
    path('subtasks/<int:pk>/', SubtaskRetrieveUpdateDestroyAPIView.as_view(), name='subtasks-update-destroy'),
    path('subtasks/<int:pk>/start/', SubtaskStartAPIView.as_view(), name='subtask-start'),
    path('subtasks/<int:pk>/complete/', SubtaskCompleteAPIView.as_view(), name='subtask-complete'),
    path('subtasks/<int:pk>/accept/', SubtaskAcceptAPIView.as_view(), name='subtask-accept'),
    path('subtasks/<int:pk>/reject/', SubtaskRejectAPIView.as_view(), name='subtask-reject'),
    path('subtasks/<int:pk>/result-edit/', SubtaskResultUpdateAPIView.as_view(), name='subtask-result-update'),

    path('status/membership/', MembershipStatusListView.as_view(), name='membership-status-list'),
    
    path('platforms/', PlatformListAPIView.as_view(), name='platform-list'),
    
    path('professions/', ProfessionListAPIView.as_view(), name='profession-list'),
    
    
    path('users/<int:pk>/idle-periods/', UserIdlePeriodsView.as_view(), name='user-idle-periods'),

]

