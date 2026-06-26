from django.contrib import admin
from .models import EnrollmentRecord, StudentLoad, AddDropChangeLog, CertificateOfRegistration

class StudentLoadInline(admin.TabularInline):
    model = StudentLoad
    extra = 0

@admin.register(EnrollmentRecord)
class EnrollmentRecordAdmin(admin.ModelAdmin):
    list_display = ['student', 'academic_year_term', 'enrollment_date', 'is_late', 'status']
    list_filter = ['status', 'is_late', 'academic_year_term']
    search_fields = ['student__student_id', 'student__last_name']
    inlines = [StudentLoadInline]

@admin.register(AddDropChangeLog)
class AddDropChangeLogAdmin(admin.ModelAdmin):
    list_display = ['student', 'transaction_type', 'section_from', 'section_to', 'date', 'processed_by']
    list_filter = ['transaction_type']

@admin.register(CertificateOfRegistration)
class CORAdmin(admin.ModelAdmin):
    list_display = ['enrollment', 'generated_at', 'generated_by']
