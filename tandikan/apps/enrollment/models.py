"""
Layer 6 — Enrollment
Enrollment records, student load, add/drop/change logs, and COR.
"""

from django.conf import settings
from django.db import models
from django.utils import timezone


class EnrollmentRecord(models.Model):
    """A student's enrollment for a specific academic year/term."""
    STATUS_CHOICES = [
        ('ENROLLED', 'Enrolled'),
        ('DROPPED', 'Dropped'),
        ('CANCELLED', 'Cancelled'),
    ]

    student = models.ForeignKey(
        'people.Student', on_delete=models.CASCADE, related_name='enrollments'
    )
    academic_year_term = models.ForeignKey(
        'institution.AcademicYearTerm', on_delete=models.CASCADE,
        related_name='enrollments'
    )
    enrollment_date = models.DateTimeField(default=timezone.now)
    is_late = models.BooleanField(default=False)
    status = models.CharField(
        max_length=15, choices=STATUS_CHOICES, default='ENROLLED'
    )

    class Meta:
        unique_together = ('student', 'academic_year_term')
        ordering = ['-enrollment_date']
        verbose_name = 'Enrollment Record'

    def __str__(self):
        return f"{self.student.student_id} — {self.academic_year_term} ({self.status})"


class StudentLoad(models.Model):
    """A single subject/section in a student's enrollment load."""
    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('DROPPED', 'Dropped'),
        ('CHANGED', 'Changed'),
    ]

    enrollment = models.ForeignKey(
        EnrollmentRecord, on_delete=models.CASCADE, related_name='student_load'
    )
    section = models.ForeignKey(
        'sections.ClassSection', on_delete=models.CASCADE,
        related_name='enrolled_students'
    )
    status = models.CharField(
        max_length=10, choices=STATUS_CHOICES, default='ACTIVE'
    )

    class Meta:
        unique_together = ('enrollment', 'section')
        verbose_name = 'Student Load'

    def __str__(self):
        return f"{self.enrollment.student.student_id} → {self.section.section_code} ({self.status})"


class AddDropChangeLog(models.Model):
    """Log of add/drop/change transactions."""
    TRANSACTION_TYPE_CHOICES = [
        ('ADD', 'Add'),
        ('DROP', 'Drop'),
        ('CHANGE', 'Change'),
    ]

    student = models.ForeignKey(
        'people.Student', on_delete=models.CASCADE,
        related_name='add_drop_change_logs'
    )
    section_from = models.ForeignKey(
        'sections.ClassSection', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='change_logs_from',
        help_text='Section being dropped/changed from'
    )
    section_to = models.ForeignKey(
        'sections.ClassSection', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='change_logs_to',
        help_text='Section being added/changed to'
    )
    transaction_type = models.CharField(
        max_length=10, choices=TRANSACTION_TYPE_CHOICES
    )
    date = models.DateTimeField(default=timezone.now)
    processed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='processed_add_drop_changes'
    )

    class Meta:
        ordering = ['-date']
        verbose_name = 'Add/Drop/Change Log'

    def __str__(self):
        return f"{self.student.student_id} — {self.transaction_type} on {self.date:%Y-%m-%d}"


class CertificateOfRegistration(models.Model):
    """Certificate of Registration (COR) — generated after enrollment."""
    enrollment = models.OneToOneField(
        EnrollmentRecord, on_delete=models.CASCADE, related_name='cor'
    )
    generated_at = models.DateTimeField(default=timezone.now)
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='generated_cors'
    )

    class Meta:
        verbose_name = 'Certificate of Registration'
        verbose_name_plural = 'Certificates of Registration'

    def __str__(self):
        return f"COR: {self.enrollment.student.student_id} — {self.enrollment.academic_year_term}"
