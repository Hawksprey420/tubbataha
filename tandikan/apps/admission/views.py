"""Views for Admission."""
from rest_framework import serializers, viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.core.permissions import IsAdminOrRegistrar
from .models import Applicant, CETResult, AdmissionRequirement, InterviewAssessment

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
