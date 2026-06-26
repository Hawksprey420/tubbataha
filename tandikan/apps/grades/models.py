"""
Layer 8 — Grades
Grade formats, grade points, grade sheets, entries, and corrections.
"""

from django.conf import settings
from django.db import models
from django.utils import timezone


class GradeFormat(models.Model):
    """Grade format definition per program classification."""
    FORMAT_TYPE_CHOICES = [
        ('1', 'Format 1 (1.0 - 5.0)'),
        ('2', 'Format 2 (A - F)'),
    ]

    academic_program_classification = models.CharField(
        max_length=20, help_text='e.g. UNDERGRADUATE, GRADUATE'
    )
    format_type = models.CharField(max_length=1, choices=FORMAT_TYPE_CHOICES)

    class Meta:
        verbose_name = 'Grade Format'

    def __str__(self):
        return f"{self.academic_program_classification} — Format {self.format_type}"


class GradePoint(models.Model):
    """Individual grade point definition."""
    grade_format = models.ForeignKey(
        GradeFormat, on_delete=models.CASCADE, related_name='grade_points'
    )
    grade_point = models.DecimalField(max_digits=3, decimal_places=1)
    letter_grade = models.CharField(max_length=5, blank=True)
    description = models.CharField(max_length=100, blank=True)
    remarks = models.CharField(max_length=50, blank=True, help_text='e.g. Passed, Failed, Dropped')
    disqualifies_scholarship = models.BooleanField(default=False)
    hide_from_faculty = models.BooleanField(default=False)
    grade_min = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        help_text='Minimum raw score for this grade'
    )
    grade_max = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        help_text='Maximum raw score for this grade'
    )

    class Meta:
        ordering = ['grade_point']
        verbose_name = 'Grade Point'

    def __str__(self):
        return f"{self.grade_point} ({self.letter_grade or self.description})"


class GradeSheet(models.Model):
    """Grade sheet — a faculty's grade submission for a section/term."""
    section = models.ForeignKey(
        'sections.ClassSection', on_delete=models.CASCADE,
        related_name='grade_sheets'
    )
    faculty = models.ForeignKey(
        'people.Faculty', on_delete=models.CASCADE,
        related_name='grade_sheets'
    )
    academic_year_term = models.ForeignKey(
        'institution.AcademicYearTerm', on_delete=models.CASCADE,
        related_name='grade_sheets'
    )
    is_submitted = models.BooleanField(default=False)
    submitted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('section', 'academic_year_term')
        verbose_name = 'Grade Sheet'

    def __str__(self):
        status = 'Submitted' if self.is_submitted else 'Draft'
        return f"Grades: {self.section.section_code} — {self.academic_year_term} ({status})"


class GradeEntry(models.Model):
    """Individual student grade entry in a grade sheet."""
    grade_sheet = models.ForeignKey(
        GradeSheet, on_delete=models.CASCADE, related_name='entries'
    )
    student = models.ForeignKey(
        'people.Student', on_delete=models.CASCADE, related_name='grade_entries'
    )
    grade_point = models.ForeignKey(
        GradePoint, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='grade_entries'
    )
    encoded_at = models.DateTimeField(default=timezone.now)
    encoded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='encoded_grades'
    )

    class Meta:
        unique_together = ('grade_sheet', 'student')
        verbose_name = 'Grade Entry'

    def __str__(self):
        grade = self.grade_point.grade_point if self.grade_point else 'N/A'
        return f"{self.student.student_id} — {grade}"


class GradeCorrection(models.Model):
    """Grade correction record — requires password auth + audit trail."""
    grade_entry = models.ForeignKey(
        GradeEntry, on_delete=models.CASCADE, related_name='corrections'
    )
    old_grade = models.ForeignKey(
        GradePoint, on_delete=models.SET_NULL, null=True,
        related_name='old_corrections'
    )
    new_grade = models.ForeignKey(
        GradePoint, on_delete=models.SET_NULL, null=True,
        related_name='new_corrections'
    )
    corrected_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='grade_corrections'
    )
    corrected_at = models.DateTimeField(default=timezone.now)
    reason = models.TextField()
    password_authenticated = models.BooleanField(
        default=False,
        help_text='Whether the correction was authenticated with password'
    )

    class Meta:
        ordering = ['-corrected_at']
        verbose_name = 'Grade Correction'

    def __str__(self):
        return f"Correction: {self.grade_entry} | {self.old_grade} → {self.new_grade}"
