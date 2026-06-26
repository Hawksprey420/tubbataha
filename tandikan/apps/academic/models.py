"""
Layer 1 — Academic Structure
Colleges, academic programs, major disciplines.
"""

from django.db import models
from django.core.validators import MinValueValidator


class College(models.Model):
    """College within the institution."""
    college_code = models.CharField(max_length=20, unique=True)
    college_name = models.CharField(max_length=200)
    college_dean = models.CharField(max_length=200, blank=True)
    campus = models.ForeignKey(
        'institution.AcademicInstitution',
        on_delete=models.CASCADE,
        related_name='colleges'
    )

    class Meta:
        ordering = ['college_code']

    def __str__(self):
        return f"{self.college_code} — {self.college_name}"


class AcademicProgram(models.Model):
    """Degree program (e.g., BSIT, BSCS, BSEd)."""
    TERM_TYPE_CHOICES = [
        ('SEMESTRAL', 'Semestral'),
        ('TRIMESTRAL', 'Trimestral'),
        ('QUARTERLY', 'Quarterly'),
    ]
    CLASSIFICATION_CHOICES = [
        ('UNDERGRADUATE', 'Undergraduate'),
        ('GRADUATE', 'Graduate'),
        ('POST_GRADUATE', 'Post-Graduate'),
        ('DIPLOMA', 'Diploma'),
    ]

    program_code = models.CharField(max_length=20, unique=True)
    program_name = models.CharField(max_length=200)
    short_name = models.CharField(max_length=50, blank=True)
    college = models.ForeignKey(College, on_delete=models.CASCADE, related_name='programs')
    term_type = models.CharField(max_length=15, choices=TERM_TYPE_CHOICES, default='SEMESTRAL')
    no_of_years = models.PositiveIntegerField(default=4)
    max_residency = models.PositiveIntegerField(
        default=8, help_text='Maximum years of residency allowed'
    )
    total_academic_subjects = models.PositiveIntegerField(default=0)
    total_academic_credit = models.PositiveIntegerField(default=0)
    normal_load_per_term = models.PositiveIntegerField(
        default=21, help_text='Normal unit load per term'
    )
    total_ge_units = models.PositiveIntegerField(default=0, verbose_name='Total GE Units')
    total_major_units = models.PositiveIntegerField(default=0)
    total_elective_units = models.PositiveIntegerField(default=0)
    total_lecture_units = models.PositiveIntegerField(default=0)
    total_non_lecture_units = models.PositiveIntegerField(default=0)
    classification = models.CharField(
        max_length=20, choices=CLASSIFICATION_CHOICES, default='UNDERGRADUATE'
    )
    thesis_option = models.BooleanField(default=False)
    board_exam = models.BooleanField(default=False, help_text='Program has a board exam')
    ladder = models.BooleanField(
        default=False, help_text='Program has a ladderized structure'
    )
    parent_program = models.ForeignKey(
        'self', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='child_programs', help_text='Parent program for ladderized programs'
    )
    date_recognized = models.DateField(null=True, blank=True)
    date_revised = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['program_code']
        verbose_name = 'Academic Program'

    def __str__(self):
        return f"{self.program_code} — {self.program_name}"


class MajorDisciplineGroup(models.Model):
    """Grouping for major disciplines."""
    group_code = models.CharField(max_length=20, unique=True)
    group_description = models.CharField(max_length=200)

    class Meta:
        verbose_name = 'Major Discipline Group'

    def __str__(self):
        return f"{self.group_code} — {self.group_description}"


class MajorDiscipline(models.Model):
    """Specific major/specialization within a program."""
    major_code = models.CharField(max_length=20, unique=True)
    major_discipline = models.CharField(max_length=200)
    major_group = models.ForeignKey(
        MajorDisciplineGroup, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='disciplines'
    )

    class Meta:
        ordering = ['major_code']

    def __str__(self):
        return f"{self.major_code} — {self.major_discipline}"
