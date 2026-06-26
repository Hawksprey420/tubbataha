"""Views for Accounting."""
from rest_framework import serializers, viewsets
from apps.core.permissions import IsAdminOrAccountingStaff, IsAdminOrRegistrar
from .models import (
    AccountGroup, AccountClassification, AccountCategory, ChartOfAccount,
    FeeTemplate, FeeTemplateEntry, Assessment, AssessmentLineItem,
    StudentLedger, StudentClearance, ExaminationPermit, ScholarGrant,
)

class ChartOfAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChartOfAccount
        fields = '__all__'

class FeeTemplateEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = FeeTemplateEntry
        fields = '__all__'

class FeeTemplateSerializer(serializers.ModelSerializer):
    entries = FeeTemplateEntrySerializer(many=True, read_only=True)
    class Meta:
        model = FeeTemplate
        fields = '__all__'

class AssessmentLineItemSerializer(serializers.ModelSerializer):
    account_name = serializers.CharField(source='account.account_name', read_only=True)
    class Meta:
        model = AssessmentLineItem
        fields = '__all__'

class AssessmentSerializer(serializers.ModelSerializer):
    line_items = AssessmentLineItemSerializer(many=True, read_only=True)
    class Meta:
        model = Assessment
        fields = '__all__'

class StudentLedgerSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentLedger
        fields = '__all__'

class StudentClearanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentClearance
        fields = '__all__'

class ExaminationPermitSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExaminationPermit
        fields = '__all__'

class ScholarGrantSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScholarGrant
        fields = '__all__'

class ChartOfAccountViewSet(viewsets.ModelViewSet):
    queryset = ChartOfAccount.objects.all()
    serializer_class = ChartOfAccountSerializer
    permission_classes = [IsAdminOrAccountingStaff]
    search_fields = ['account_code', 'account_name']

class FeeTemplateViewSet(viewsets.ModelViewSet):
    queryset = FeeTemplate.objects.prefetch_related('entries').all()
    serializer_class = FeeTemplateSerializer
    permission_classes = [IsAdminOrAccountingStaff]
    filterset_fields = ['academic_program', 'year_level', 'academic_year_term']

class AssessmentViewSet(viewsets.ModelViewSet):
    queryset = Assessment.objects.prefetch_related('line_items').all()
    serializer_class = AssessmentSerializer
    permission_classes = [IsAdminOrAccountingStaff]
    filterset_fields = ['student', 'academic_year_term', 'is_finalized']

class StudentLedgerViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = StudentLedgerSerializer
    permission_classes = [IsAdminOrAccountingStaff]
    def get_queryset(self):
        student_id = self.kwargs.get('student_pk')
        if student_id:
            return StudentLedger.objects.filter(student__student_id=student_id)
        return StudentLedger.objects.all()

class StudentClearanceViewSet(viewsets.ModelViewSet):
    serializer_class = StudentClearanceSerializer
    permission_classes = [IsAdminOrAccountingStaff]
    def get_queryset(self):
        student_id = self.kwargs.get('student_pk')
        if student_id:
            return StudentClearance.objects.filter(student__student_id=student_id)
        return StudentClearance.objects.all()

class ExaminationPermitViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ExaminationPermitSerializer
    permission_classes = [IsAdminOrAccountingStaff]
    def get_queryset(self):
        student_id = self.kwargs.get('student_pk')
        if student_id:
            return ExaminationPermit.objects.filter(student__student_id=student_id)
        return ExaminationPermit.objects.all()
