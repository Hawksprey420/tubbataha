"""Views for Enrollment."""
from rest_framework import serializers, viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.core.permissions import IsAdminOrRegistrar, IsStaff
from .models import EnrollmentRecord, StudentLoad, AddDropChangeLog, CertificateOfRegistration

class StudentLoadSerializer(serializers.ModelSerializer):
    section_code = serializers.CharField(source='section.section_code', read_only=True)
    subject_code = serializers.CharField(source='section.subject.subject_code', read_only=True)
    subject_title = serializers.CharField(source='section.subject.subject_title', read_only=True)
    schedule = serializers.SerializerMethodField()
    class Meta:
        model = StudentLoad
        fields = '__all__'
    def get_schedule(self, obj):
        s = obj.section
        return f"{s.schedule_day} {s.schedule_time_start}-{s.schedule_time_end}" if s.schedule_day else ''

class EnrollmentRecordSerializer(serializers.ModelSerializer):
    student_load = StudentLoadSerializer(many=True, read_only=True)
    student_name = serializers.SerializerMethodField()
    class Meta:
        model = EnrollmentRecord
        fields = '__all__'
    def get_student_name(self, obj):
        return f"{obj.student.last_name}, {obj.student.first_name}"

class CORSerializer(serializers.ModelSerializer):
    enrollment = EnrollmentRecordSerializer(read_only=True)
    class Meta:
        model = CertificateOfRegistration
        fields = '__all__'

class AddDropChangeLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AddDropChangeLog
        fields = '__all__'

class EnrollmentRecordViewSet(viewsets.ModelViewSet):
    queryset = EnrollmentRecord.objects.select_related('student', 'academic_year_term').prefetch_related('student_load__section__subject').all()
    serializer_class = EnrollmentRecordSerializer
    permission_classes = [IsStaff]
    filterset_fields = ['student', 'academic_year_term', 'status']

    @action(detail=False, methods=['post'], url_path='enroll')
    def enroll(self, request):
        """
        POST /api/v1/enrollment/enroll/
        Body: { "student_id": "...", "academic_year_term_id": N, "section_ids": [N, ...] }

        Runs the 8-rule validation engine, then creates enrollment + assessment.
        """
        from apps.people.models import Student
        from apps.institution.models import AcademicYearTerm
        from apps.sections.models import ClassSection
        from .services.enrollment_engine import validate_enrollment
        from .services.fee_computation import compute_assessment

        student_id = request.data.get('student_id')
        ay_term_id = request.data.get('academic_year_term_id')
        section_ids = request.data.get('section_ids', [])

        try:
            student = Student.objects.get(student_id=student_id)
            ay_term = AcademicYearTerm.objects.get(pk=ay_term_id)
        except (Student.DoesNotExist, AcademicYearTerm.DoesNotExist) as e:
            return Response({'detail': str(e)}, status=status.HTTP_404_NOT_FOUND)

        # Run 8-rule validation
        validation = validate_enrollment(student, ay_term, section_ids)

        if not validation.is_eligible:
            return Response({
                'is_eligible': False,
                'blocking_reasons': validation.blocking_reasons,
                'warnings': validation.warnings,
            }, status=status.HTTP_400_BAD_REQUEST)

        # Create enrollment record
        from django.db import transaction as db_transaction
        sections = ClassSection.objects.filter(pk__in=section_ids).select_related('subject')

        with db_transaction.atomic():
            enrollment, created = EnrollmentRecord.objects.get_or_create(
                student=student,
                academic_year_term=ay_term,
                defaults={'is_late': validation.is_late},
            )
            for section in sections:
                StudentLoad.objects.get_or_create(
                    enrollment=enrollment,
                    section=section,
                    defaults={'status': 'ACTIVE'},
                )
                section.current_enrollment_count += 1
                section.save()

            # Generate assessment
            assessment = compute_assessment(student, ay_term, list(sections), validation.is_late)

            # Generate COR
            cor, _ = CertificateOfRegistration.objects.get_or_create(
                enrollment=enrollment,
                defaults={'generated_by': request.user},
            )

        return Response({
            'is_eligible': True,
            'enrollment_id': enrollment.pk,
            'cor_id': cor.pk,
            'assessment_total': float(assessment.total_amount),
            'is_late': validation.is_late,
            'warnings': validation.warnings,
        }, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'], url_path='add-drop-change')
    def add_drop_change(self, request):
        """
        POST /api/v1/enrollment/add-drop-change/
        Body: { "student_id": "...", "academic_year_term_id": N,
                "type": "ADD"|"DROP"|"CHANGE",
                "section_id": N, "from_section_id": N (for CHANGE) }
        """
        from apps.people.models import Student
        from apps.institution.models import AcademicYearTerm
        from .services.add_drop_change import add_subject, drop_subject, change_subject

        student_id = request.data.get('student_id')
        ay_term_id = request.data.get('academic_year_term_id')
        txn_type = request.data.get('type', '').upper()

        try:
            student = Student.objects.get(student_id=student_id)
            ay_term = AcademicYearTerm.objects.get(pk=ay_term_id)
        except (Student.DoesNotExist, AcademicYearTerm.DoesNotExist) as e:
            return Response({'detail': str(e)}, status=status.HTTP_404_NOT_FOUND)

        if txn_type == 'ADD':
            success, msg = add_subject(student, ay_term, request.data.get('section_id'), request.user)
        elif txn_type == 'DROP':
            success, msg = drop_subject(student, ay_term, request.data.get('section_id'), request.user)
        elif txn_type == 'CHANGE':
            success, msg = change_subject(
                student, ay_term,
                request.data.get('from_section_id'),
                request.data.get('section_id'),
                request.user,
            )
        else:
            return Response({'detail': 'Invalid type. Use ADD, DROP, or CHANGE.'}, status=status.HTTP_400_BAD_REQUEST)

        if success:
            return Response({'detail': msg}, status=status.HTTP_200_OK)
        else:
            return Response({'detail': msg}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'], url_path='cor')
    def cor(self, request, pk=None):
        """GET /api/v1/enrollment/{id}/cor/"""
        enrollment = self.get_object()
        try:
            cor = enrollment.cor
            return Response(CORSerializer(cor).data)
        except CertificateOfRegistration.DoesNotExist:
            return Response({'detail': 'COR not yet generated.'}, status=status.HTTP_404_NOT_FOUND)
