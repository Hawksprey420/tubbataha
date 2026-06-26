from django.contrib import admin
from .models import Applicant, CETResult, AdmissionRequirement, InterviewAssessment

class CETResultInline(admin.StackedInline):
    model = CETResult
    extra = 0

class RequirementInline(admin.TabularInline):
    model = AdmissionRequirement
    extra = 0

class InterviewInline(admin.StackedInline):
    model = InterviewAssessment
    extra = 0

@admin.register(Applicant)
class ApplicantAdmin(admin.ModelAdmin):
    list_display = ['application_no', 'first_name', 'last_name', 'academic_program', 'status', 'date_applied']
    list_filter = ['status', 'applicant_type', 'academic_program']
    search_fields = ['application_no', 'first_name', 'last_name']
    inlines = [CETResultInline, RequirementInline, InterviewInline]
