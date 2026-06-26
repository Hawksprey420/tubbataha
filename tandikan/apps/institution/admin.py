from django.contrib import admin
from .models import (
    AcademicInstitution, AcademicYearTerm, EnrollmentPeriod,
    AddDropChangePeriod, GradeEncodingPeriod, ScholarshipProvider,
    RegistrationConfig,
)


@admin.register(AcademicInstitution)
class AcademicInstitutionAdmin(admin.ModelAdmin):
    list_display = ['campus_code', 'campus_name', 'head_of_institution', 'classification']
    search_fields = ['campus_name', 'campus_code']


class EnrollmentPeriodInline(admin.StackedInline):
    model = EnrollmentPeriod
    extra = 0


class AddDropChangePeriodInline(admin.StackedInline):
    model = AddDropChangePeriod
    extra = 0


class GradeEncodingPeriodInline(admin.StackedInline):
    model = GradeEncodingPeriod
    extra = 0


class RegistrationConfigInline(admin.StackedInline):
    model = RegistrationConfig
    extra = 0


@admin.register(AcademicYearTerm)
class AcademicYearTermAdmin(admin.ModelAdmin):
    list_display = ['academic_year', 'term', 'is_active']
    list_filter = ['is_active', 'term']
    inlines = [EnrollmentPeriodInline, AddDropChangePeriodInline,
               GradeEncodingPeriodInline, RegistrationConfigInline]


@admin.register(ScholarshipProvider)
class ScholarshipProviderAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'acronym', 'group']
    list_filter = ['group']
    search_fields = ['name', 'code', 'acronym']
