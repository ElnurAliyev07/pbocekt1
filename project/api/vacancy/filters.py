from django_filters import rest_framework as filters

from apps.vacancy.models import WorkspaceVacancy, VacancyCategory, WorkMode, WorkScheduler

from apps.workspace.models import Workspace

class WorkspaceVacancyFilter(filters.FilterSet):
    workspace = filters.ModelChoiceFilter(
        queryset=Workspace.objects.all(),
        label="Workspace"
    )
    category = filters.ModelChoiceFilter(
        queryset=VacancyCategory.objects.all(),
        label="Category"
    )
    work_modes = filters.ModelMultipleChoiceFilter(
        queryset=WorkMode.objects.all(),
        field_name="work_modes",
        label="Work Modes",
        conjoined=False  # Set to True if all selected modes must match
    )
    work_schedulers = filters.ModelMultipleChoiceFilter(
        queryset=WorkScheduler.objects.all(),
        field_name="work_schedulers",
        label="Work Schedulers",
        conjoined=False  # Set to True if all selected schedulers must match
    )
    

    class Meta:
        model = WorkspaceVacancy
        fields = [
            'category', 'work_modes', 'work_schedulers',
        ]
