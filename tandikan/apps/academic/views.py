"""Serializers, Views, URLs for Academic Structure."""
from rest_framework import serializers, viewsets
from apps.core.permissions import IsAdminOrRegistrar
from .models import College, AcademicProgram, MajorDisciplineGroup, MajorDiscipline


# --- Serializers ---
class CollegeSerializer(serializers.ModelSerializer):
    class Meta:
        model = College
        fields = '__all__'

class AcademicProgramSerializer(serializers.ModelSerializer):
    college_name = serializers.CharField(source='college.college_name', read_only=True)
    class Meta:
        model = AcademicProgram
        fields = '__all__'

class MajorDisciplineGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = MajorDisciplineGroup
        fields = '__all__'

class MajorDisciplineSerializer(serializers.ModelSerializer):
    class Meta:
        model = MajorDiscipline
        fields = '__all__'


# --- Views ---
class CollegeViewSet(viewsets.ModelViewSet):
    queryset = College.objects.all()
    serializer_class = CollegeSerializer
    permission_classes = [IsAdminOrRegistrar]
    search_fields = ['college_name', 'college_code']

class AcademicProgramViewSet(viewsets.ModelViewSet):
    queryset = AcademicProgram.objects.select_related('college').all()
    serializer_class = AcademicProgramSerializer
    permission_classes = [IsAdminOrRegistrar]
    filterset_fields = ['college', 'classification', 'term_type']
    search_fields = ['program_code', 'program_name']

class MajorDisciplineViewSet(viewsets.ModelViewSet):
    queryset = MajorDiscipline.objects.all()
    serializer_class = MajorDisciplineSerializer
    permission_classes = [IsAdminOrRegistrar]
    search_fields = ['major_code', 'major_discipline']

class MajorDisciplineGroupViewSet(viewsets.ModelViewSet):
    queryset = MajorDisciplineGroup.objects.all()
    serializer_class = MajorDisciplineGroupSerializer
    permission_classes = [IsAdminOrRegistrar]
    search_fields = ['group_code', 'group_description']
