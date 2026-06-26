"""
Layer 7 — Accounting & Payments
Chart of accounts, fee templates, assessments, ledger, clearance, and scholarships.
"""

from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone


class AccountGroup(models.Model):
    """Top-level account grouping (e.g., Fund Group)."""
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.code} — {self.name}"


class AccountClassification(models.Model):
    """Account classification."""
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.code} — {self.name}"


class AccountCategory(models.Model):
    """Account category."""
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)

    class Meta:
        verbose_name_plural = 'Account Categories'

    def __str__(self):
        return f"{self.code} — {self.name}"


class ChartOfAccount(models.Model):
    """Chart of Accounts entry."""
    ACCOUNT_TYPE_CHOICES = [
        ('INCOME', 'Income'),
        ('EXPENSE', 'Expense'),
    ]

    account_code = models.CharField(max_length=30, unique=True)
    account_name = models.CharField(max_length=200)
    short_name = models.CharField(max_length=50, blank=True)
    fund_group = models.ForeignKey(
        AccountGroup, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='accounts'
    )
    classification = models.ForeignKey(
        AccountClassification, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='accounts'
    )
    account_type = models.CharField(
        max_length=10, choices=ACCOUNT_TYPE_CHOICES, default='INCOME'
    )
    category = models.ForeignKey(
        AccountCategory, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='accounts'
    )

    class Meta:
        ordering = ['account_code']
        verbose_name = 'Chart of Account'

    def __str__(self):
        return f"{self.account_code} — {self.account_name}"


class FeeTemplate(models.Model):
    """Fee template defining fees for a program/year-level/term combination."""
    template_code = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=200, blank=True)
    academic_program = models.ForeignKey(
        'academic.AcademicProgram', on_delete=models.CASCADE,
        related_name='fee_templates'
    )
    year_level = models.PositiveIntegerField(default=1)
    academic_year_term = models.ForeignKey(
        'institution.AcademicYearTerm', on_delete=models.CASCADE,
        related_name='fee_templates'
    )
    is_foreign_student = models.BooleanField(default=False)
    is_flat_rate = models.BooleanField(
        default=False, help_text='If True, use flat rate instead of per-unit'
    )
    flat_rate_amount = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        help_text='Used only when is_flat_rate is True'
    )

    class Meta:
        verbose_name = 'Fee Template'

    def __str__(self):
        return f"{self.template_code} — {self.academic_program.program_code} Y{self.year_level}"


class FeeTemplateEntry(models.Model):
    """Individual fee line item in a fee template."""
    template = models.ForeignKey(
        FeeTemplate, on_delete=models.CASCADE, related_name='entries'
    )
    subject = models.ForeignKey(
        'curriculum.Subject', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='fee_entries',
        help_text='If null, this is a miscellaneous/fixed fee'
    )
    account = models.ForeignKey(
        ChartOfAccount, on_delete=models.CASCADE, related_name='fee_entries'
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = 'Fee Template Entry'

    def __str__(self):
        return f"{self.template.template_code} — {self.account.account_name}: {self.amount}"


class SubjectSpecialFee(models.Model):
    """Special fees attached to specific subjects."""
    subject = models.ForeignKey(
        'curriculum.Subject', on_delete=models.CASCADE,
        related_name='special_fees'
    )
    account = models.ForeignKey(
        ChartOfAccount, on_delete=models.CASCADE,
        related_name='subject_special_fees'
    )
    academic_year_term = models.ForeignKey(
        'institution.AcademicYearTerm', on_delete=models.CASCADE,
        related_name='subject_special_fees'
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        unique_together = ('subject', 'account', 'academic_year_term')
        verbose_name = 'Subject Special Fee'

    def __str__(self):
        return f"{self.subject.subject_code} — {self.account.account_name}: {self.amount}"


class Assessment(models.Model):
    """Student assessment/billing for a term."""
    student = models.ForeignKey(
        'people.Student', on_delete=models.CASCADE, related_name='assessments'
    )
    academic_year_term = models.ForeignKey(
        'institution.AcademicYearTerm', on_delete=models.CASCADE,
        related_name='assessments'
    )
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    is_finalized = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('student', 'academic_year_term')

    def __str__(self):
        return f"Assessment: {self.student.student_id} — {self.academic_year_term} — ₱{self.total_amount}"


class AssessmentLineItem(models.Model):
    """Individual line item in an assessment."""
    assessment = models.ForeignKey(
        Assessment, on_delete=models.CASCADE, related_name='line_items'
    )
    account = models.ForeignKey(
        ChartOfAccount, on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='assessment_line_items'
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = 'Assessment Line Item'

    def __str__(self):
        return f"{self.assessment} — {self.account.account_name}: ₱{self.amount}"


class PromissoryNote(models.Model):
    """Promissory note for deferred payment."""
    student = models.ForeignKey(
        'people.Student', on_delete=models.CASCADE, related_name='promissory_notes'
    )
    academic_year_term = models.ForeignKey(
        'institution.AcademicYearTerm', on_delete=models.CASCADE,
        related_name='promissory_notes'
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    due_date = models.DateField()
    is_fulfilled = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Promissory Note'

    def __str__(self):
        status = '✓' if self.is_fulfilled else '✗'
        return f"{status} PN: {self.student.student_id} — ₱{self.amount} due {self.due_date}"


class DebitCreditMemo(models.Model):
    """Debit or credit memo adjustment."""
    MEMO_TYPE_CHOICES = [
        ('DEBIT', 'Debit'),
        ('CREDIT', 'Credit'),
    ]

    student = models.ForeignKey(
        'people.Student', on_delete=models.CASCADE, related_name='memos'
    )
    account = models.ForeignKey(
        ChartOfAccount, on_delete=models.CASCADE, related_name='memos'
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    memo_type = models.CharField(max_length=10, choices=MEMO_TYPE_CHOICES)
    date = models.DateField(default=timezone.now)
    reason = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Debit/Credit Memo'

    def __str__(self):
        return f"{self.memo_type}: {self.student.student_id} — ₱{self.amount}"


class StudentLedger(models.Model):
    """Student ledger entry — running debit/credit/balance."""
    student = models.ForeignKey(
        'people.Student', on_delete=models.CASCADE, related_name='ledger_entries'
    )
    account = models.ForeignKey(
        ChartOfAccount, on_delete=models.CASCADE, related_name='ledger_entries'
    )
    debit = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    credit = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    date = models.DateField(default=timezone.now)
    description = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ['-date']
        verbose_name = 'Student Ledger'

    def __str__(self):
        return f"{self.student.student_id} — {self.account.account_code} — Bal: ₱{self.balance}"


class StudentClearance(models.Model):
    """Student clearance status per term."""
    student = models.ForeignKey(
        'people.Student', on_delete=models.CASCADE, related_name='clearances'
    )
    academic_year_term = models.ForeignKey(
        'institution.AcademicYearTerm', on_delete=models.CASCADE,
        related_name='clearances'
    )
    is_cleared = models.BooleanField(default=False)
    cleared_by = models.ForeignKey(
        'people.Employee', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='cleared_students'
    )
    cleared_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('student', 'academic_year_term')
        verbose_name = 'Student Clearance'

    def __str__(self):
        status = '✓' if self.is_cleared else '✗'
        return f"{status} Clearance: {self.student.student_id} — {self.academic_year_term}"


class ExaminationPermit(models.Model):
    """Examination permit — issued when student meets payment requirements."""
    student = models.ForeignKey(
        'people.Student', on_delete=models.CASCADE, related_name='exam_permits'
    )
    academic_year_term = models.ForeignKey(
        'institution.AcademicYearTerm', on_delete=models.CASCADE,
        related_name='exam_permits'
    )
    issued_at = models.DateTimeField(default=timezone.now)
    is_valid = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Examination Permit'

    def __str__(self):
        return f"Exam Permit: {self.student.student_id} — {self.academic_year_term}"


class ScholarGrant(models.Model):
    """Scholarship grant applied to a student for a specific term."""
    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('REVOKED', 'Revoked'),
        ('COMPLETED', 'Completed'),
    ]

    student = models.ForeignKey(
        'people.Student', on_delete=models.CASCADE, related_name='scholar_grants'
    )
    provider = models.ForeignKey(
        'institution.ScholarshipProvider', on_delete=models.CASCADE,
        related_name='grants'
    )
    academic_year_term = models.ForeignKey(
        'institution.AcademicYearTerm', on_delete=models.CASCADE,
        related_name='scholar_grants'
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='ACTIVE')

    class Meta:
        unique_together = ('student', 'provider', 'academic_year_term')
        verbose_name = 'Scholar Grant'

    def __str__(self):
        return f"{self.student.student_id} — {self.provider.acronym} — ₱{self.amount}"
