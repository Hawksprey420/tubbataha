from django.contrib import admin
from .models import Employee, Faculty, Student, StudentProfile

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['employee_id', 'first_name', 'last_name', 'role', 'email']
    list_filter = ['role']
    search_fields = ['employee_id', 'first_name', 'last_name']

@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display = ['employee', 'department', 'specialization']
    list_filter = ['department']

class StudentProfileInline(admin.StackedInline):
    model = StudentProfile
    extra = 0

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'first_name', 'last_name', 'academic_program', 'year_level', 'status']
    list_filter = ['status', 'student_type', 'academic_program', 'year_level']
    search_fields = ['student_id', 'first_name', 'last_name']
    inlines = [StudentProfileInline]
