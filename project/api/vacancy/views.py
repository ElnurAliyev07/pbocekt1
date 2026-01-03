from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView, ListAPIView, CreateAPIView
from rest_framework import filters

from django_filters.rest_framework import DjangoFilterBackend

from drf_spectacular.utils import extend_schema


from utils.api.pagination.page_number_pagination import CustomPageNumberPagination
from utils.api.mixins.response import CustomResponseMixin

from apps.vacancy.models import WorkspaceVacancy, VacancyCategory, WorkMode, WorkScheduler, VacancyApplicant

from .serializers import WorkspaceVacancySerializer, WorkspaceVacancyCreateSerializer, WorkspaceVacancyUpdateSerializer, VacancyCategorySerializer, WorkModeSerializer, WorkSchedulerSerializer, VacancyApplicantSerializer    
from .filters import WorkspaceVacancyFilter


@extend_schema(tags=['Vacancy'])
class WorkspaceVacancyListAPIView(ListAPIView):
    queryset = WorkspaceVacancy.objects.all()
    serializer_class = WorkspaceVacancySerializer
    pagination_class = CustomPageNumberPagination
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ["title", ]
    filterset_class = WorkspaceVacancyFilter


@extend_schema(tags=['Vacancy'])
class WorkspaceVacancyCreateAPIView(CreateAPIView):
    queryset = WorkspaceVacancy.objects.all()
    serializer_class = WorkspaceVacancyCreateSerializer
    
    
    


@extend_schema(tags=['Vacancy'])
class WorkspaceVacancyDetailAPIView(CustomResponseMixin, RetrieveUpdateDestroyAPIView):
    queryset = WorkspaceVacancy.objects.all()
    serializer_class = WorkspaceVacancySerializer
    lookup_field ='slug'

    def get_serializer(self, *args, **kwargs):
        if self.request.method == 'PUT' or self.request.method == 'PATCH':
            return WorkspaceVacancyUpdateSerializer
        return super().get_serializer(*args, **kwargs)
 
 
@extend_schema(tags=['Vacancy'])
class VacancyCategoryListAPIView(ListAPIView):
    queryset = VacancyCategory.objects.all()
    serializer_class = VacancyCategorySerializer
    
    

@extend_schema(tags=['Vacancy'])
class WorkModeListAPIView(ListAPIView):
    queryset = WorkMode.objects.all()
    serializer_class = WorkModeSerializer
    
    
@extend_schema(tags=['Vacancy'])
class WorkSchedulerListAPIView(ListAPIView):
    queryset = WorkScheduler.objects.all()
    serializer_class = WorkSchedulerSerializer
    

@extend_schema(tags=['Vacancy'])
class VacancyApplicantListAPIView(ListAPIView):
    queryset = VacancyApplicant.objects.all()
    serializer_class = VacancyApplicantSerializer
    
    def get_queryset(self):
        return self.queryset.filter(vacancy=self.kwargs['slug'])