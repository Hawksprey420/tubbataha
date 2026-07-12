"""Views for Grades."""
from rest_framework import serializers, viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.core.permissions import IsAdminOrRegistrar, IsAdminOrFaculty
from .models import GradeFormat, GradePoint, GradeSheet, GradeEntry, GradeCorrection

class GradeFormatSerializer(serializers.ModelSerializer):
    class Meta:
        model = GradeFormat
        fields = '__all__'

class GradePointSerializer(serializers.ModelSerializer):
    class Meta:
        model = GradePoint
        fields = '__all__'

class GradeEntrySerializer(serializers.ModelSerializer):
    grade_value = serializers.DecimalField(source='grade_point.grade_point', max_digits=3, decimal_places=1, read_only=True)
    student_name = serializers.SerializerMethodField()
    class Meta:
        model = GradeEntry
        fields = '__all__'
    def get_student_name(self, obj):
        return f"{obj.student.last_name}, {obj.student.first_name}"

class GradeCorrectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = GradeCorrection
        fields = '__all__'

class GradeSheetSerializer(serializers.ModelSerializer):
    entries = GradeEntrySerializer(many=True, read_only=True)
    class Meta:
        model = GradeSheet
        fields = '__all__'

class GradeFormatViewSet(viewsets.ModelViewSet):
    queryset = GradeFormat.objects.all()
    serializer_class = GradeFormatSerializer
    permission_classes = [IsAdminOrRegistrar]

class GradePointViewSet(viewsets.ModelViewSet):
    queryset = GradePoint.objects.select_related('grade_format').all()
    serializer_class = GradePointSerializer
    permission_classes = [IsAdminOrRegistrar]
    filterset_fields = ['grade_format']

class GradeSheetViewSet(viewsets.ModelViewSet):
    queryset = GradeSheet.objects.prefetch_related('entries__student', 'entries__grade_point').all()
    serializer_class = GradeSheetSerializer
    permission_classes = [IsAdminOrFaculty]
    filterset_fields = ['faculty', 'academic_year_term', 'is_submitted']

    @action(detail=True, methods=['post'], url_path='encode')
    def encode(self, request, pk=None):
        """POST /api/v1/grades/grade-sheets/{id}/encode/"""
        grade_sheet = self.get_object()
        entries_data = request.data.get('entries', [])
        for entry_data in entries_data:
            GradeEntry.objects.update_or_create(
                grade_sheet=grade_sheet,
                student_id=entry_data['student_id'],
                defaults={
                    'grade_point_id': entry_data.get('grade_point_id'),
                    'encoded_by': request.user,
                }
            )
        return Response({'detail': f'{len(entries_data)} grades encoded.'})

    @action(detail=True, methods=['post'], url_path='correct')
    def correct(self, request, pk=None):
        """POST /api/v1/grades/grade-sheets/{id}/correct/"""
        grade_entry_id = request.data.get('grade_entry_id')
        new_grade_id = request.data.get('new_grade_point_id')
        reason = request.data.get('reason', '')
        try:
            entry = GradeEntry.objects.get(pk=grade_entry_id, grade_sheet_id=pk)
            GradeCorrection.objects.create(
                grade_entry=entry,
                old_grade=entry.grade_point,
                new_grade_id=new_grade_id,
                corrected_by=request.user,
                reason=reason,
                password_authenticated=True,
            )
            entry.grade_point_id = new_grade_id
            entry.save()
            return Response({'detail': 'Grade corrected.'})
        except GradeEntry.DoesNotExist:
            return Response({'detail': 'Grade entry not found.'}, status=status.HTTP_404_NOT_FOUND)
