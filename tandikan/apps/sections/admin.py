from django.contrib import admin
from .models import Room, ClassSection

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['building', 'room_number', 'capacity']

@admin.register(ClassSection)
class ClassSectionAdmin(admin.ModelAdmin):
    list_display = ['section_code', 'subject', 'academic_year_term', 'faculty', 'schedule_day',
                    'schedule_time_start', 'schedule_time_end', 'current_enrollment_count']
    list_filter = ['academic_year_term', 'section_type']
    search_fields = ['section_code', 'subject__subject_code']
