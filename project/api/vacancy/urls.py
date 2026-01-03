from django.urls import path
from .views import WorkspaceVacancyListAPIView, WorkspaceVacancyCreateAPIView, WorkspaceVacancyDetailAPIView, VacancyCategoryListAPIView, WorkModeListAPIView, WorkSchedulerListAPIView, VacancyApplicantListAPIView  


urlpatterns = [
    path('', WorkspaceVacancyListAPIView.as_view(), name='vacancy-list'),
    path('create/', WorkspaceVacancyCreateAPIView.as_view(), name='vacancy-create'),
    path('categories/', VacancyCategoryListAPIView.as_view(), name='vacancy-category-list'),
    path('work-modes/', WorkModeListAPIView.as_view(), name='work-mode-list'),
    path('work-schedulers/', WorkSchedulerListAPIView.as_view(), name='work-scheduler-list'),

    path('<slug:slug>/', WorkspaceVacancyDetailAPIView.as_view(), name='vacancy-detail'),
    path('<slug:slug>/applicants/', VacancyApplicantListAPIView.as_view(), name='vacancy-applicant-list'),
]
