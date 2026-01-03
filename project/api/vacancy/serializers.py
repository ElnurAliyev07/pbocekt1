from rest_framework import serializers

from apps.vacancy.models import VacancyApplicant, WorkspaceVacancy, WorkScheduler, VacancyCategory, WorkMode, VacancyRequirement, VacancyDesription
from apps.workspace.models import Workspace

from ..user.serializers import UserListSerializer

class VacancyCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = VacancyCategory
        fields = '__all__'


class WorkSchedulerSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkScheduler
        fields = '__all__'


class WorkModeSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkMode
        fields = '__all__'

class VacancyDesriptionSerializer(serializers.ModelSerializer): 
    class Meta:
        model = VacancyDesription
        fields = ['description']
        
class VacancyRequirementSerializer(serializers.ModelSerializer): 
    class Meta:
        model = VacancyRequirement
        fields = ['requirement']
        
class WorkspaceSeralizer(serializers.ModelSerializer):
    class Meta:
        model = Workspace
        fields = ['title']
        
class WorkspaceVacancySerializer(serializers.ModelSerializer):
    work_schedulers = WorkSchedulerSerializer(many=True, read_only=True)
    category = VacancyCategorySerializer(read_only=True)
    work_modes = WorkModeSerializer(many=True, read_only=True)
    vacancy_descriptions = VacancyDesriptionSerializer(many=True, read_only=True)
    vacancy_requirements = VacancyRequirementSerializer(many=True, read_only=True)
    creator = UserListSerializer(read_only=True)
    workspace = WorkspaceSeralizer(read_only=True)
    
    class Meta:
        model = WorkspaceVacancy
        fields = ['id', 'slug', 'title', 'started', 'workspace', 'creator', 'category', 'ended', 'establishment', 'location', 'experience_start', 'experience_finish', 'work_schedulers', 'work_modes', 'salary', 'view_count', 'is_active', 'created', 'updated', 'vacancy_descriptions', 'vacancy_requirements']
        read_only_fields = ['is_active', ]


class WorkspaceVacancyCreateSerializer(serializers.ModelSerializer):
    vacancy_descriptions = serializers.ListField(
        child=serializers.CharField(),
        write_only=True,
        required=False
    )
    vacancy_requirements = serializers.ListField(
        child=serializers.CharField(),
        write_only=True,
        required=False
    )

    class Meta:
        model = WorkspaceVacancy
        fields = ['title', 'workspace', 'category', 'started', 'ended', 'establishment', 'location', 'experience_start', 'experience_finish', 'work_schedulers', 'work_modes', 'salary', 'vacancy_descriptions', 'vacancy_requirements']

    def create(self, validated_data):
        descriptions = validated_data.pop('vacancy_descriptions', [])
        requirements = validated_data.pop('vacancy_requirements', [])

        vacancy = WorkspaceVacancy.objects.create(**validated_data)

        for description in descriptions:
            VacancyDesription.objects.create(
                vacancy=vacancy,
                description=description
            )

        for requirement in requirements:
            VacancyRequirement.objects.create(
                vacancy=vacancy,
                requirement=requirement
            )

        return vacancy


class WorkspaceVacancyUpdateSerializer(serializers.ModelSerializer):
    vacancy_descriptions = serializers.ListField(
        child=serializers.CharField(),
        write_only=True,
        required=False
    )
    vacancy_requirements = serializers.ListField(
        child=serializers.CharField(),
        write_only=True,
        required=False
    )

    class Meta:
        model = WorkspaceVacancy
        fields = ['title', 'category', 'started', 'ended', 'establishment', 
                 'location', 'experience_start', 'experience_finish', 
                 'work_schedulers', 'work_modes', 'salary', 
                 'vacancy_descriptions', 'vacancy_requirements']

    def update(self, instance, validated_data):
        descriptions = validated_data.pop('vacancy_descriptions', None)
        requirements = validated_data.pop('vacancy_requirements', None)

        # Mevcut instance'ı güncelle
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        # Eğer yeni açıklamalar gönderildiyse, eskileri sil ve yenilerini ekle
        if descriptions is not None:
            instance.vacancy_descriptions.all().delete()
            for description in descriptions:
                VacancyDesription.objects.create(
                    vacancy=instance,
                    description=description
                )

        # Eğer yeni gereksinimler gönderildiyse, eskileri sil ve yenilerini ekle
        if requirements is not None:
            instance.vacancy_requirements.all().delete()
            for requirement in requirements:
                VacancyRequirement.objects.create(
                    vacancy=instance,
                    requirement=requirement
                )

        return instance


class VacancyApplicantSerializer(serializers.ModelSerializer):
    class Meta:
        model = VacancyApplicant
        fields = '__all__'


