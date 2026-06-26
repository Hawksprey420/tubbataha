"""Views for People."""
from rest_framework import serializers, viewsets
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

class StudentProfileViewSet(viewsets.ModelViewSet):
    queryset = StudentProfile.objects.all()
    serializer_class = StudentProfileSerializer
    permission_classes = [IsAdminOrRegistrar]
    lookup_field = 'student__student_id'
