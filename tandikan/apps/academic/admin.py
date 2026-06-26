from django.contrib import admin
from .models import College, AcademicProgram, MajorDisciplineGroup, MajorDiscipline

@admin.register(College)
class CollegeAdmin(admin.ModelAdmin):
    list_display = ['college_code', 'college_name', 'college_dean', 'campus']
    search_fields = ['college_name', 'college_code']

@admin.register(AcademicProgram)
class AcademicProgramAdmin(admin.ModelAdmin):
    list_display = ['program_code', 'program_name', 'college', 'no_of_years', 'classification']
    list_filter = ['college', 'classification', 'term_type']
    search_fields = ['program_code', 'program_name']

@admin.register(MajorDisciplineGroup)
class MajorDisciplineGroupAdmin(admin.ModelAdmin):
    list_display = ['group_code', 'group_description']

@admin.register(MajorDiscipline)
class MajorDisciplineAdmin(admin.ModelAdmin):
    list_display = ['major_code', 'major_discipline', 'major_group']
    list_filter = ['major_group']
