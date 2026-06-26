"""
Layer 2 — Curriculum
Subjects, prerequisites, program curricula, and course outlines.
"""

from django.db import models
from django.core.validators import MinValueValidator


class Subject(models.Model):
    """Subject master record."""
    SUBJECT_MODE_CHOICES = [
        ('LECTURE', 'Lecture'),
        ('LABORATORY', 'Laboratory'),
        ('LECTURE_LAB', 'Lecture + Laboratory'),
        ('PRACTICUM', 'Practicum'),
        ('THESIS', 'Thesis'),
        ('OJT', 'On-the-Job Training'),
    ]
    SUBJECT_LEVEL_CHOICES = [
        ('UNDERGRADUATE', 'Undergraduate'),
        ('GRADUATE', 'Graduate'),
    ]

    subject_code = models.CharField(max_length=20, unique=True)
    subject_title = models.CharField(max_length=200)
    subject_description = models.TextField(blank=True)
    academic_units = models.DecimalField(
        max_digits=4, decimal_places=1, default=3,
        validators=[MinValueValidator(0)]
    )
    credited_units = models.DecimalField(
        max_digits=4, decimal_places=1, default=3,
        validators=[MinValueValidator(0)]
    )
    lecture_hours = models.DecimalField(
        max_digits=4, decimal_places=1, default=3,
        validators=[MinValueValidator(0)]
    )
    lab_units = models.DecimalField(
        max_digits=4, decimal_places=1, default=0,
        validators=[MinValueValidator(0)]
    )
    lab_hours = models.DecimalField(
        max_digits=4, decimal_places=1, default=0,
        validators=[MinValueValidator(0)]
    )
    is_ge = models.BooleanField(default=False, verbose_name='Is GE Subject')
    is_major = models.BooleanField(default=False)
    is_elective = models.BooleanField(default=False)
    include_in_gwa = models.BooleanField(default=True, verbose_name='Include in GWA')
    subject_area = models.CharField(max_length=100, blank=True)
    subject_mode = models.CharField(
        max_length=20, choices=SUBJECT_MODE_CHOICES, default='LECTURE'
    )
    subject_level = models.CharField(
        max_length=20, choices=SUBJECT_LEVEL_CHOICES, default='UNDERGRADUATE'
    )
    min_class_size = models.PositiveIntegerField(default=15)
    max_class_size = models.PositiveIntegerField(default=50)

    class Meta:
        ordering = ['subject_code']

    def __str__(self):
        return f"{self.subject_code} — {self.subject_title}"


class SubjectPrerequisite(models.Model):
    """Prerequisite relationship between subjects."""
    subject = models.ForeignKey(
        Subject, on_delete=models.CASCADE, related_name='prerequisites'
    )
    prerequisite = models.ForeignKey(
        Subject, on_delete=models.CASCADE, related_name='prerequisite_for'
    )

    class Meta:
        unique_together = ('subject', 'prerequisite')
        verbose_name = 'Subject Prerequisite'

    def __str__(self):
        return f"{self.prerequisite.subject_code} → {self.subject.subject_code}"


class ProgramCurriculum(models.Model):
    """A specific curriculum version for a program + major combination."""
    curriculum_code = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=200, blank=True)
    notes = models.TextField(blank=True)
    academic_program = models.ForeignKey(
        'academic.AcademicProgram', on_delete=models.CASCADE,
        related_name='curricula'
    )
    major_discipline = models.ForeignKey(
        'academic.MajorDiscipline', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='curricula'
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Program Curriculum'
        verbose_name_plural = 'Program Curricula'

    def __str__(self):
        return f"{self.curriculum_code} — {self.academic_program.program_code}"


class CourseOutlineEntry(models.Model):
    """A subject's position in a curriculum (year level + term)."""
    TERM_CHOICES = [
        ('1ST', '1st Semester'),
        ('2ND', '2nd Semester'),
        ('SUM', 'Summer'),
    ]

    curriculum = models.ForeignKey(
        ProgramCurriculum, on_delete=models.CASCADE,
        related_name='course_outline'
    )
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    year_level = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    term = models.CharField(max_length=3, choices=TERM_CHOICES)

    class Meta:
        unique_together = ('curriculum', 'subject')
        ordering = ['year_level', 'term']
        verbose_name = 'Course Outline Entry'

    def __str__(self):
        return f"{self.curriculum.curriculum_code} | Y{self.year_level}-{self.term} | {self.subject.subject_code}"
