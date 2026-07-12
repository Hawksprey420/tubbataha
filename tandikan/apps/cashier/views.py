"""Views for Cashier."""
from rest_framework import serializers, viewsets
from apps.core.permissions import IsAdminOrCashier
from .models import CashierSession, Payment, OfficialReceipt, CashCountSheet

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'

class OfficialReceiptSerializer(serializers.ModelSerializer):
    payment = PaymentSerializer(read_only=True)
    class Meta:
        model = OfficialReceipt
        fields = '__all__'

class CashierSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = CashierSession
        fields = '__all__'

class CashCountSheetSerializer(serializers.ModelSerializer):
    class Meta:
        model = CashCountSheet
        fields = '__all__'

class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.select_related('student', 'received_by').all()
    serializer_class = PaymentSerializer
    permission_classes = [IsAdminOrCashier]
    filterset_fields = ['student', 'academic_year_term', 'payment_method']

class OfficialReceiptViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = OfficialReceipt.objects.select_related('payment').all()
    serializer_class = OfficialReceiptSerializer
    permission_classes = [IsAdminOrCashier]

class CashierSessionViewSet(viewsets.ModelViewSet):
    queryset = CashierSession.objects.select_related('cashier').all()
    serializer_class = CashierSessionSerializer
    permission_classes = [IsAdminOrCashier]
    filterset_fields = ['cashier']

class CashCountSheetViewSet(viewsets.ModelViewSet):
    queryset = CashCountSheet.objects.select_related('session').all()
    serializer_class = CashCountSheetSerializer
    permission_classes = [IsAdminOrCashier]
    filterset_fields = ['session']
