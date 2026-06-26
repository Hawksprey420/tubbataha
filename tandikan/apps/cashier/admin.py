from django.contrib import admin
from .models import CashierSession, Payment, OfficialReceipt, CashCountSheet

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['student', 'amount', 'payment_method', 'reference_no', 'paid_at']
    list_filter = ['payment_method', 'academic_year_term']
    search_fields = ['student__student_id', 'reference_no']

@admin.register(OfficialReceipt)
class OfficialReceiptAdmin(admin.ModelAdmin):
    list_display = ['or_number', 'payment', 'issued_at']

admin.site.register(CashierSession)
admin.site.register(CashCountSheet)
