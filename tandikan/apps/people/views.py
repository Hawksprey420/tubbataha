"""Views for People."""
from rest_framework import serializers, viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.core.permissions import IsAdminOrRegistrar, IsOwnerOrStaff
from .models import Employee, Faculty, Student, StudentProfile

class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = '__all__'

class FacultySerializer(serializers.ModelSerializer):
    employee_name = serializers.SerializerMethodField()
    class Meta:
        model = Faculty
        fields = '__all__'
    def get_employee_name(self, obj):
        return str(obj.employee)

class StudentProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentProfile
        fields = '__all__'

class StudentSerializer(serializers.ModelSerializer):
    profile = StudentProfileSerializer(read_only=True)
    program_code = serializers.CharField(source='academic_program.program_code', read_only=True)
    class Meta:
        model = Student
        fields = '__all__'

class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer
    permission_classes = [IsAdminOrRegistrar]
    search_fields = ['employee_id', 'first_name', 'last_name']

class FacultyViewSet(viewsets.ModelViewSet):
    queryset = Faculty.objects.select_related('employee', 'department').all()
    serializer_class = FacultySerializer
    permission_classes = [IsAdminOrRegistrar]

class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.select_related('academic_program', 'curriculum', 'campus').all()
    serializer_class = StudentSerializer
    permission_classes = [IsAdminOrRegistrar]
    filterset_fields = ['academic_program', 'year_level', 'status', 'student_type']
    search_fields = ['student_id', 'first_name', 'last_name']

    @action(detail=True, methods=['get'], url_path='current-load')
    def current_load(self, request, pk=None):
        """
        GET /api/v1/students/{id}/current-load/
        Enrolled sections, units, and schedule for the active term (plan.md Tool A).
        """
        from apps.institution.models import AcademicYearTerm
        from apps.enrollment.models import EnrollmentRecord, StudentLoad

        student = self.get_object()
        active_term = AcademicYearTerm.objects.filter(is_active=True).first()
        if not active_term:
            return Response(
                {'error': 'No active academic term configured.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        enrollment = EnrollmentRecord.objects.filter(
            student=student, academic_year_term=active_term
        ).first()
        if not enrollment:
            return Response({
                'student_id': student.student_id,
                'term': str(active_term),
                'is_enrolled': False,
                'sections': [],
                'total_units': 0,
            })

        loads = StudentLoad.objects.filter(
            enrollment=enrollment, status='ACTIVE'
        ).select_related('section__subject', 'section__faculty__employee', 'section__room')

        sections = []
        total_units = 0
        for load in loads:
            section = load.section
            subject = section.subject
            total_units += float(subject.academic_units)
            sections.append({
                'section_code': section.section_code,
                'subject_code': subject.subject_code,
                'subject_title': subject.subject_title,
                'units': float(subject.academic_units),
                'schedule_day': section.schedule_day,
                'schedule_time_start': str(section.schedule_time_start) if section.schedule_time_start else None,
                'schedule_time_end': str(section.schedule_time_end) if section.schedule_time_end else None,
                'room': str(section.room) if section.room else None,
                'faculty': str(section.faculty.employee) if section.faculty else None,
            })

        return Response({
            'student_id': student.student_id,
            'term': str(active_term),
            'is_enrolled': True,
            'enrollment_status': enrollment.status,
            'sections': sections,
            'total_units': total_units,
        })

class StudentProfileViewSet(viewsets.ModelViewSet):
    queryset = StudentProfile.objects.all()
    serializer_class = StudentProfileSerializer
    permission_classes = [IsAdminOrRegistrar]
    lookup_field = 'student__student_id'
