"""Views for Sections & Scheduling."""
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.core.permissions import IsAdminOrRegistrar, IsAdminOrFaculty
from .models import Room, ClassSection

class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = '__all__'

class ClassSectionSerializer(serializers.ModelSerializer):
    subject_code = serializers.CharField(source='subject.subject_code', read_only=True)
    subject_title = serializers.CharField(source='subject.subject_title', read_only=True)
    faculty_name = serializers.SerializerMethodField()
    class Meta:
        model = ClassSection
        fields = '__all__'
    def get_faculty_name(self, obj):
        return str(obj.faculty.employee) if obj.faculty else None

class RoomViewSet(viewsets.ModelViewSet):
    queryset = Room.objects.all()
    serializer_class = RoomSerializer
    permission_classes = [IsAdminOrRegistrar]

class ClassSectionViewSet(viewsets.ModelViewSet):
    queryset = ClassSection.objects.select_related('subject', 'faculty__employee', 'room', 'academic_year_term').all()
    serializer_class = ClassSectionSerializer
    permission_classes = [IsAdminOrFaculty]
    filterset_fields = ['academic_year_term', 'subject', 'faculty', 'section_type']
    search_fields = ['section_code', 'subject__subject_code']

    @action(detail=True, methods=['get'], url_path='schedule')
    def schedule(self, request, pk=None):
        """GET /api/v1/sections/{id}/schedule/ — schedule details for one section."""
        section = self.get_object()
        return Response({
            'section_code': section.section_code,
            'subject_code': section.subject.subject_code,
            'subject_title': section.subject.subject_title,
            'section_type': section.section_type,
            'schedule_day': section.schedule_day,
            'schedule_time_start': str(section.schedule_time_start) if section.schedule_time_start else None,
            'schedule_time_end': str(section.schedule_time_end) if section.schedule_time_end else None,
            'room': str(section.room) if section.room else None,
            'faculty': str(section.faculty.employee) if section.faculty else None,
            'term': str(section.academic_year_term),
        })

    @action(detail=True, methods=['get'], url_path='class-list')
    def class_list(self, request, pk=None):
        """GET /api/v1/sections/{id}/class-list/ — enrolled students in a section."""
        from apps.enrollment.models import StudentLoad

        section = self.get_object()
        loads = StudentLoad.objects.filter(
            section=section, status='ACTIVE'
        ).select_related('enrollment__student__academic_program')

        students = [
            {
                'student_id': load.enrollment.student.student_id,
                'name': f'{load.enrollment.student.last_name}, {load.enrollment.student.first_name}',
                'program': (
                    load.enrollment.student.academic_program.program_code
                    if load.enrollment.student.academic_program else None
                ),
                'year_level': load.enrollment.student.year_level,
                'enrollment_status': load.enrollment.status,
            }
            for load in loads
        ]

        return Response({
            'section_code': section.section_code,
            'subject_code': section.subject.subject_code,
            'term': str(section.academic_year_term),
            'total_enrolled': len(students),
            'students': students,
        })
