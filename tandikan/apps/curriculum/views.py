"""Views for Curriculum."""
from rest_framework import serializers, viewsets
from apps.core.permissions import IsAdminOrRegistrar
from .models import Subject, SubjectPrerequisite, ProgramCurriculum, CourseOutlineEntry

class SubjectSerializer(serializers.ModelSerializer):
    prerequisites = serializers.SerializerMethodField()
    class Meta:
        model = Subject
        fields = '__all__'
    def get_prerequisites(self, obj):
        return list(obj.prerequisites.values_list('prerequisite__subject_code', flat=True))

class SubjectPrerequisiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubjectPrerequisite
        fields = '__all__'

class CourseOutlineEntrySerializer(serializers.ModelSerializer):
    subject_code = serializers.CharField(source='subject.subject_code', read_only=True)
    subject_title = serializers.CharField(source='subject.subject_title', read_only=True)
    class Meta:
        model = CourseOutlineEntry
        fields = '__all__'

class ProgramCurriculumSerializer(serializers.ModelSerializer):
    course_outline = CourseOutlineEntrySerializer(many=True, read_only=True)
    class Meta:
        model = ProgramCurriculum
        fields = '__all__'

class SubjectViewSet(viewsets.ModelViewSet):
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer
    permission_classes = [IsAdminOrRegistrar]
    filterset_fields = ['is_ge', 'is_major', 'is_elective', 'subject_mode', 'subject_level']
    search_fields = ['subject_code', 'subject_title']

class ProgramCurriculumViewSet(viewsets.ModelViewSet):
    queryset = ProgramCurriculum.objects.prefetch_related('course_outline__subject').all()
    serializer_class = ProgramCurriculumSerializer
    permission_classes = [IsAdminOrRegistrar]
    filterset_fields = ['academic_program', 'is_active']

class CourseOutlineEntryViewSet(viewsets.ModelViewSet):
    serializer_class = CourseOutlineEntrySerializer
    permission_classes = [IsAdminOrRegistrar]
    def get_queryset(self):
        curriculum_id = self.kwargs.get('curriculum_pk')
        if curriculum_id:
            return CourseOutlineEntry.objects.filter(curriculum_id=curriculum_id)
        return CourseOutlineEntry.objects.all()
