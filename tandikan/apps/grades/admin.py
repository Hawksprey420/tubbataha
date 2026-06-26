from django.contrib import admin
from .models import GradeFormat, GradePoint, GradeSheet, GradeEntry, GradeCorrection

@admin.register(GradeFormat)
class GradeFormatAdmin(admin.ModelAdmin):
    list_display = ['academic_program_classification', 'format_type']

@admin.register(GradePoint)
class GradePointAdmin(admin.ModelAdmin):
    list_display = ['grade_format', 'grade_point', 'letter_grade', 'description', 'remarks']

class GradeEntryInline(admin.TabularInline):
    model = GradeEntry
    extra = 0

@admin.register(GradeSheet)
class GradeSheetAdmin(admin.ModelAdmin):
    list_display = ['section', 'faculty', 'academic_year_term', 'is_submitted']
    list_filter = ['is_submitted', 'academic_year_term']
    inlines = [GradeEntryInline]

@admin.register(GradeCorrection)
class GradeCorrectionAdmin(admin.ModelAdmin):
    list_display = ['grade_entry', 'old_grade', 'new_grade', 'corrected_by', 'corrected_at']
    readonly_fields = ['grade_entry', 'old_grade', 'new_grade', 'corrected_by', 'corrected_at', 'reason']
