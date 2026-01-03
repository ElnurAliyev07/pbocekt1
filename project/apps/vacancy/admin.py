from django.contrib import admin

from .models import WorkspaceVacancy, WorkScheduler, WorkMode, VacancyCategory, VacancyApplicant, VacancyDesription, VacancyRequirement, VacancyApplicantStatusHistory



admin.site.register(WorkScheduler)
admin.site.register(WorkMode)
admin.site.register(VacancyCategory)

class VacancyRequirementInline(admin.TabularInline):
    model = VacancyRequirement
    extra = 1
    

class VacancyDesriptionInline(admin.TabularInline):
    model = VacancyDesription
    extra = 1


@admin.register(WorkspaceVacancy)
class WorkspaceVacancyAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'created')
    inlines = [VacancyRequirementInline, VacancyDesriptionInline]
    filter_horizontal = ('work_modes', 'work_schedulers')  # ManyToMany alanları için
    # readonly_fields = ('slug', 'view_count')

class VacancyApplicantStatusHistoryInline(admin.TabularInline):
    model = VacancyApplicantStatusHistory
    extra = 0
    readonly_fields = ('previous_status', 'new_status', 'changed_at', 'changed_by')
    

@admin.register(VacancyApplicant)
class VacancyApplicantAdmin(admin.ModelAdmin):
    inlines = [VacancyApplicantStatusHistoryInline, ]
    list_display = ('user', 'vacancy', 'created', 'status')