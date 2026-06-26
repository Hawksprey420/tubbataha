"""
Layer 5 — Admission
Applicants, CET results, admission requirements, and interview assessments.
"""

from django.db import models


class Applicant(models.Model):
    """Admission applicant record."""
    APPLICANT_TYPE_CHOICES = [
        ('FRESHMEN', 'Freshmen'),
        ('TRANSFEREE', 'Transferee'),
        ('CROSS_ENROLLEE', 'Cross Enrollee'),
        ('RETURNEE', 'Returnee'),
    ]
    STATUS_CHOICES = [
        ('IN_PROCESS', 'In Process'),
        ('ADMITTED', 'Admitted'),
        ('DENIED', 'Denied'),
    ]

    application_no = models.CharField(max_length=30, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    campus = models.ForeignKey(
        'institution.AcademicInstitution', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='applicants'
    )
    academic_program = models.ForeignKey(
        'academic.AcademicProgram', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='applicants'
    )
    academic_year_term = models.ForeignKey(
        'institution.AcademicYearTerm', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='applicants'
    )
    applicant_type = models.CharField(
        max_length=20, choices=APPLICANT_TYPE_CHOICES, default='FRESHMEN'
    )
    status = models.CharField(
        max_length=15, choices=STATUS_CHOICES, default='IN_PROCESS'
    )
    personal_info = models.JSONField(default=dict, blank=True)
    family_background = models.JSONField(default=dict, blank=True)
    educational_background = models.JSONField(default=dict, blank=True)
    date_applied = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_applied']

    def __str__(self):
        return f"{self.application_no} — {self.last_name}, {self.first_name} ({self.status})"


class CETResult(models.Model):
    """College Entrance Test results for an applicant."""
    applicant = models.OneToOneField(
        Applicant, on_delete=models.CASCADE, related_name='cet_result'
    )
    raw_scores_json = models.JSONField(
        default=dict, blank=True,
        help_text='Raw scores per subject area'
    )
    percentile_equivalents_json = models.JSONField(
        default=dict, blank=True,
        help_text='Percentile equivalents per subject area'
    )
    total_raw_score = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    general_average = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    gwa = models.DecimalField(
        max_digits=4, decimal_places=2, default=0,
        verbose_name='GWA', help_text='General Weighted Average from secondary school'
    )
    math_grade = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    science_grade = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    english_grade = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    cat_score = models.DecimalField(
        max_digits=6, decimal_places=2, default=0,
        verbose_name='CAT Score',
        help_text='Computed Admission Test score'
    )
    rank = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        verbose_name = 'CET Result'

    def __str__(self):
        return f"CET: {self.applicant.application_no} — CAT: {self.cat_score}"


class AdmissionRequirement(models.Model):
    """Tracks submission of admission requirements."""
    REQUIREMENT_TYPE_CHOICES = [
        ('FORM_137', 'Form 137'),
        ('FORM_138', 'Form 138'),
        ('BIRTH_CERTIFICATE', 'Birth Certificate'),
        ('GOOD_MORAL', 'Certificate of Good Moral'),
        ('ID_PHOTOS', 'ID Photos'),
        ('MEDICAL_CERT', 'Medical Certificate'),
        ('TOR', 'Transcript of Records'),
        ('HONORABLE_DISMISSAL', 'Honorable Dismissal'),
        ('OTHER', 'Other'),
    ]

    applicant = models.ForeignKey(
        Applicant, on_delete=models.CASCADE, related_name='requirements'
    )
    requirement_type = models.CharField(max_length=30, choices=REQUIREMENT_TYPE_CHOICES)
    is_submitted = models.BooleanField(default=False)
    submitted_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ('applicant', 'requirement_type')
        verbose_name = 'Admission Requirement'

    def __str__(self):
        status = '✓' if self.is_submitted else '✗'
        return f"{status} {self.get_requirement_type_display()} — {self.applicant.application_no}"


class InterviewAssessment(models.Model):
    """Interview assessment for an applicant."""
    RECOMMENDATION_CHOICES = [
        ('PASSED', 'Passed'),
        ('FAILED', 'Failed'),
    ]

    applicant = models.OneToOneField(
        Applicant, on_delete=models.CASCADE, related_name='interview'
    )
    skills_rating_json = models.JSONField(
        default=dict, blank=True,
        help_text='Skills rating breakdown as JSON'
    )
    overall_recommendation = models.CharField(
        max_length=10, choices=RECOMMENDATION_CHOICES, blank=True
    )
    remarks = models.TextField(blank=True)
    conducted_by = models.ForeignKey(
        'people.Employee', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='conducted_interviews'
    )
    conducted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Interview Assessment'

    def __str__(self):
        return f"Interview: {self.applicant.application_no} — {self.overall_recommendation}"
