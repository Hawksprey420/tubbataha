"""
Layer 4 — Sections & Scheduling
Class sections, rooms, and schedule assignments.
"""

from django.db import models
from django.core.validators import MinValueValidator


class Room(models.Model):
    """Room/venue for class sections."""
    building = models.CharField(max_length=100)
    room_number = models.CharField(max_length=50)
    capacity = models.PositiveIntegerField(default=40, validators=[MinValueValidator(1)])

    class Meta:
        unique_together = ('building', 'room_number')
        ordering = ['building', 'room_number']

    def __str__(self):
        return f"{self.building} — {self.room_number} (Cap: {self.capacity})"


class ClassSection(models.Model):
    """A class section offering for a subject in a given term."""
    SECTION_TYPE_CHOICES = [
        ('BLOCK', 'Block Section'),
        ('FREE', 'Free Section'),
    ]
    DAY_CHOICES = [
        ('M', 'Monday'),
        ('T', 'Tuesday'),
        ('W', 'Wednesday'),
        ('Th', 'Thursday'),
        ('F', 'Friday'),
        ('S', 'Saturday'),
        ('Su', 'Sunday'),
        ('MWF', 'Mon/Wed/Fri'),
        ('TTh', 'Tue/Thu'),
        ('MW', 'Mon/Wed'),
        ('TF', 'Tue/Fri'),
        ('WS', 'Wed/Sat'),
    ]

    section_code = models.CharField(max_length=50)
    subject = models.ForeignKey(
        'curriculum.Subject', on_delete=models.CASCADE,
        related_name='sections'
    )
    academic_year_term = models.ForeignKey(
        'institution.AcademicYearTerm', on_delete=models.CASCADE,
        related_name='sections'
    )
    section_type = models.CharField(
        max_length=10, choices=SECTION_TYPE_CHOICES, default='FREE'
    )
    faculty = models.ForeignKey(
        'people.Faculty', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='sections'
    )
    room = models.ForeignKey(
        Room, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='sections'
    )
    schedule_day = models.CharField(max_length=10, choices=DAY_CHOICES, blank=True)
    schedule_time_start = models.TimeField(null=True, blank=True)
    schedule_time_end = models.TimeField(null=True, blank=True)
    current_enrollment_count = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['section_code']
        verbose_name = 'Class Section'

    def __str__(self):
        return f"{self.section_code} | {self.subject.subject_code} | {self.schedule_day} {self.schedule_time_start}-{self.schedule_time_end}"

    @property
    def is_full(self):
        return self.current_enrollment_count >= self.subject.max_class_size
