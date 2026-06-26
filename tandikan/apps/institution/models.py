"""
Layer 0 — Institution & Configuration
PRISMS-derived models for campus setup, academic calendar, and registration config.
"""

from django.db import models
from django.core.validators import MinValueValidator


class AcademicInstitution(models.Model):
    """Campus/institution master record."""
    campus_name = models.CharField(max_length=200)
    campus_code = models.CharField(max_length=20, unique=True)
    address = models.TextField(blank=True)
    logo = models.ImageField(upload_to='institution/logos/', blank=True, null=True)
    head_of_institution = models.CharField(max_length=200, blank=True)
    classification = models.CharField(max_length=100, blank=True,
                                      help_text='e.g. Main Campus, Satellite Campus')

    class Meta:
        verbose_name = 'Academic Institution'
        verbose_name_plural = 'Academic Institutions'

    def __str__(self):
        return f"{self.campus_name} ({self.campus_code})"


class AcademicYearTerm(models.Model):
    """Academic year and term configuration with registration expiration."""
    TERM_CHOICES = [
        ('1ST', '1st Semester'),
        ('2ND', '2nd Semester'),
        ('SUM', 'Summer'),
    ]

    academic_year = models.CharField(max_length=9, help_text='e.g. 2025-2026')
    term = models.CharField(max_length=3, choices=TERM_CHOICES)
    expiration_period_of_registration = models.PositiveIntegerField(
        default=30, help_text='Days before registration expires'
    )
    is_active = models.BooleanField(default=False)

    class Meta:
        unique_together = ('academic_year', 'term')
        ordering = ['-academic_year', 'term']
        verbose_name = 'Academic Year/Term'

    def __str__(self):
        return f"{self.academic_year} — {self.get_term_display()}"


class EnrollmentPeriod(models.Model):
    """Enrollment window dates for a given academic year/term."""
    academic_year_term = models.OneToOneField(
        AcademicYearTerm, on_delete=models.CASCADE, related_name='enrollment_period'
    )
    start_date = models.DateField()
    end_date = models.DateField()
    late_enrollment_date = models.DateField(
        help_text='Date after which late enrollment fee applies'
    )

    class Meta:
        verbose_name = 'Enrollment Period'

    def __str__(self):
        return f"Enrollment: {self.start_date} to {self.end_date} ({self.academic_year_term})"


class AddDropChangePeriod(models.Model):
    """Add/Drop/Change window dates."""
    academic_year_term = models.OneToOneField(
        AcademicYearTerm, on_delete=models.CASCADE, related_name='add_drop_change_period'
    )
    add_change_start = models.DateField()
    add_change_end = models.DateField()
    drop_start = models.DateField()
    drop_end = models.DateField()

    class Meta:
        verbose_name = 'Add/Drop/Change Period'

    def __str__(self):
        return f"Add/Drop: {self.add_change_start} to {self.drop_end} ({self.academic_year_term})"


class GradeEncodingPeriod(models.Model):
    """Faculty grade encoding window."""
    academic_year_term = models.OneToOneField(
        AcademicYearTerm, on_delete=models.CASCADE, related_name='grade_encoding_period'
    )
    encoding_start = models.DateField()
    encoding_end = models.DateField()

    class Meta:
        verbose_name = 'Grade Encoding Period'

    def __str__(self):
        return f"Encoding: {self.encoding_start} to {self.encoding_end} ({self.academic_year_term})"


class ScholarshipProvider(models.Model):
    """Scholarship provider registry."""
    SCHOLARSHIP_GROUP_CHOICES = [
        ('GOVERNMENT', 'Government'),
        ('PRIVATE', 'Private'),
        ('INSTITUTIONAL', 'Institutional'),
        ('EXTERNAL', 'External'),
    ]

    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=200)
    short_name = models.CharField(max_length=50, blank=True)
    acronym = models.CharField(max_length=20, blank=True)
    group = models.CharField(max_length=20, choices=SCHOLARSHIP_GROUP_CHOICES, default='GOVERNMENT')

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.acronym or self.code} — {self.name}"


class RegistrationConfig(models.Model):
    """
    Registration/assessment configuration flags.
    Controls enrollment behavior per academic year/term.
    """
    academic_year_term = models.OneToOneField(
        AcademicYearTerm, on_delete=models.CASCADE, related_name='registration_config'
    )
    allow_balance_to_register = models.BooleanField(
        default=False,
        help_text='If False, student must have zero balance to register'
    )
    charge_reservation_fee = models.BooleanField(default=True)
    reservation_fee_amount = models.DecimalField(
        max_digits=10, decimal_places=2, default=0,
        validators=[MinValueValidator(0)]
    )
    charge_late_enrollment_fee = models.BooleanField(default=True)
    late_enrollment_fee_amount = models.DecimalField(
        max_digits=10, decimal_places=2, default=0,
        validators=[MinValueValidator(0)]
    )
    charge_lab_fee_on_lab_units = models.BooleanField(
        default=True,
        help_text='If True, lab fees are computed from lab units'
    )
    lab_fee_rate = models.DecimalField(
        max_digits=10, decimal_places=2, default=0,
        help_text='Fee per lab unit'
    )
    revision_fee_amount = models.DecimalField(
        max_digits=10, decimal_places=2, default=0,
        help_text='Fee charged per add/drop/change transaction'
    )

    class Meta:
        verbose_name = 'Registration Config'

    def __str__(self):
        return f"Config: {self.academic_year_term}"
