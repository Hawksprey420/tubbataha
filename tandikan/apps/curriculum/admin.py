from django.contrib import admin
from .models import Subject, SubjectPrerequisite, ProgramCurriculum, CourseOutlineEntry

class PrerequisiteInline(admin.TabularInline):
    model = SubjectPrerequisite
    fk_name = 'subject'
    extra = 0

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['subject_code', 'subject_title', 'academic_units', 'lab_units', 'subject_mode']
    list_filter = ['is_ge', 'is_major', 'is_elective', 'subject_mode']
    search_fields = ['subject_code', 'subject_title']
    inlines = [PrerequisiteInline]

class CourseOutlineInline(admin.TabularInline):
    model = CourseOutlineEntry
    extra = 0

@admin.register(ProgramCurriculum)
class ProgramCurriculumAdmin(admin.ModelAdmin):
    list_display = ['curriculum_code', 'academic_program', 'major_discipline', 'is_active']
    list_filter = ['is_active', 'academic_program']
    inlines = [CourseOutlineInline]
