"""Views for Admission."""
from decimal import Decimal, InvalidOperation

from rest_framework import serializers, viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from apps.core.permissions import IsAdminOrRegistrar
from .models import Applicant, CETResult, AdmissionRequirement, InterviewAssessment
from .services.cat_ranking import rank_applicants

class CETResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = CETResult
        fields = '__all__'

class AdmissionRequirementSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdmissionRequirement
        fields = '__all__'

class InterviewAssessmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewAssessment
        fields = '__all__'

class ApplicantSerializer(serializers.ModelSerializer):
    cet_result = CETResultSerializer(read_only=True)
    requirements = AdmissionRequirementSerializer(many=True, read_only=True)
    interview = InterviewAssessmentSerializer(read_only=True)
    class Meta:
        model = Applicant
        fields = '__all__'

class ApplicantViewSet(viewsets.ModelViewSet):
    queryset = Applicant.objects.prefetch_related('requirements').all()
    serializer_class = ApplicantSerializer
    permission_classes = [IsAdminOrRegistrar]
    filterset_fields = ['status', 'applicant_type', 'academic_program', 'academic_year_term']
    search_fields = ['application_no', 'first_name', 'last_name']

    @action(detail=True, methods=['post'])
    def admit(self, request, pk=None):
        applicant = self.get_object()
        applicant.status = 'ADMITTED'
        applicant.save()
        return Response({'status': 'admitted', 'application_no': applicant.application_no})

    @action(detail=True, methods=['post'])
    def deny(self, request, pk=None):
        applicant = self.get_object()
        applicant.status = 'DENIED'
        applicant.save()
        return Response({'status': 'denied', 'application_no': applicant.application_no})

class CETResultViewSet(viewsets.ModelViewSet):
    queryset = CETResult.objects.all()
    serializer_class = CETResultSerializer
    permission_classes = [IsAdminOrRegistrar]


@api_view(['GET'])
@permission_classes([IsAdminOrRegistrar])
def rankings(request):
    """
    GET /api/v1/admissions/rankings/?program={id}&term={id}
    CAT rankings per academic program per AY/term (plan.md Section 2.6).
    Optional query params: exam_weight, gwa_weight (decimals summing to 1.0).
    """
    program_id = request.query_params.get('program')
    term_id = request.query_params.get('term')
    if not program_id or not term_id:
        return Response(
            {'error': 'Query params "program" and "term" are required.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        exam_weight = Decimal(request.query_params.get('exam_weight', '0.60'))
        gwa_weight = Decimal(request.query_params.get('gwa_weight', '0.40'))
    except InvalidOperation:
        return Response(
            {'error': 'exam_weight and gwa_weight must be decimal numbers.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    ranked = rank_applicants(
        academic_program_id=int(program_id),
        academic_year_term_id=int(term_id),
        exam_weight=exam_weight,
        gwa_weight=gwa_weight,
    )

    return Response({
        'program': int(program_id),
        'term': int(term_id),
        'exam_weight': str(exam_weight),
        'gwa_weight': str(gwa_weight),
        'total_ranked': len(ranked),
        'rankings': [
            {
                'rank': rank,
                'application_no': applicant.application_no,
                'applicant_name': f'{applicant.last_name}, {applicant.first_name}',
                'status': applicant.status,
                'cat_score': float(score),
            }
            for applicant, score, rank in ranked
        ],
    })
