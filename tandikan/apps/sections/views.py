"""Views for Sections & Scheduling."""
from rest_framework import serializers, viewsets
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
