"""
Layer 9 — Cashier
Cashier sessions, payments, official receipts, and cash count sheets.
"""

from django.db import models
from django.utils import timezone


class CashierSession(models.Model):
    """Cashier session — tracks opening/closing balances."""
    cashier = models.ForeignKey(
        'people.Employee', on_delete=models.CASCADE,
        related_name='cashier_sessions'
    )
    opened_at = models.DateTimeField(default=timezone.now)
    closed_at = models.DateTimeField(null=True, blank=True)
    opening_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    class Meta:
        ordering = ['-opened_at']
        verbose_name = 'Cashier Session'

    def __str__(self):
        status = 'Open' if not self.closed_at else 'Closed'
        return f"Session: {self.cashier} — {self.opened_at:%Y-%m-%d} ({status})"


class Payment(models.Model):
    """Payment record."""
    PAYMENT_METHOD_CHOICES = [
        ('CASH', 'Cash'),
        ('PAYMONGO', 'PayMongo QRPH'),
        ('PAYPAL', 'PayPal'),
    ]

    student = models.ForeignKey(
        'people.Student', on_delete=models.CASCADE, related_name='payments'
    )
    academic_year_term = models.ForeignKey(
        'institution.AcademicYearTerm', on_delete=models.CASCADE,
        related_name='payments'
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_method = models.CharField(
        max_length=10, choices=PAYMENT_METHOD_CHOICES, default='CASH'
    )
    reference_no = models.CharField(
        max_length=100, blank=True,
        help_text='Payment gateway reference number'
    )
    paid_at = models.DateTimeField(default=timezone.now)
    received_by = models.ForeignKey(
        'people.Employee', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='received_payments'
    )

    class Meta:
        ordering = ['-paid_at']

    def __str__(self):
        return f"₱{self.amount} — {self.student.student_id} via {self.payment_method}"


class OfficialReceipt(models.Model):
    """Official Receipt — generated after payment."""
    payment = models.OneToOneField(
        Payment, on_delete=models.CASCADE, related_name='receipt'
    )
    or_number = models.CharField(max_length=50, unique=True, verbose_name='OR Number')
    issued_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = 'Official Receipt'

    def __str__(self):
        return f"OR#{self.or_number} — {self.payment}"


class CashCountSheet(models.Model):
    """Cash count sheet for a cashier session."""
    session = models.OneToOneField(
        CashierSession, on_delete=models.CASCADE, related_name='cash_count'
    )
    denomination_breakdown_json = models.JSONField(
        default=dict, blank=True,
        help_text='Breakdown by denomination'
    )
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    class Meta:
        verbose_name = 'Cash Count Sheet'

    def __str__(self):
        return f"Cash Count: {self.session} — ₱{self.total}"
