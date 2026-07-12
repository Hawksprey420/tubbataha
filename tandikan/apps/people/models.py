"""
Layer 3 — People
Employees, faculty, students, and student profiles.
"""

from django.conf import settings
from django.db import models


class Employee(models.Model):
    """University employee record."""
    ROLE_CHOICES = [
        ('FACULTY', 'Faculty'),
        ('REGISTRAR', 'Registrar'),
        ('CASHIER', 'Cashier'),
        ('ACCOUNTING', 'Accounting Staff'),
        ('ADMIN', 'Administrator'),
    ]

    employee_id = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    signature_image = models.ImageField(
        upload_to='employees/signatures/', blank=True, null=True
    )
    email = models.EmailField(blank=True)
    contact_no = models.CharField(max_length=20, blank=True)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='employee_profile'
    )
    assigned_college = models.ForeignKey(
        'academic.College', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='college_admins',
        help_text='Scope anchor for the college_admin PRISMS role'
    )
    assigned_campus = models.ForeignKey(
        'institution.AcademicInstitution', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='campus_admins',
        help_text='Scope anchor for the campus_admin PRISMS role'
    )

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.employee_id} — {self.last_name}, {self.first_name}"


class Faculty(models.Model):
    """Faculty member — linked to employee record."""
    employee = models.OneToOneField(
        Employee, on_delete=models.CASCADE, related_name='faculty_profile'
    )
    department = models.ForeignKey(
        'academic.College', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='faculty_members'
    )
    specialization = models.CharField(max_length=200, blank=True)
    is_department_chair = models.BooleanField(
        default=False,
        help_text='Scope anchor for the department_chair PRISMS role — chairs their own `department` (College)'
    )

    class Meta:
        verbose_name_plural = 'Faculty'

    def __str__(self):
        return f"Faculty: {self.employee}"


class Student(models.Model):
    """Student master record."""
    STUDENT_TYPE_CHOICES = [
        ('FRESHMEN', 'Freshmen'),
        ('TRANSFEREE', 'Transferee'),
        ('CROSS_ENROLLEE', 'Cross Enrollee'),
        ('RETURNEE', 'Returnee'),
    ]
    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('INACTIVE', 'Inactive'),
        ('GRADUATING', 'Graduating'),
        ('GRADUATED', 'Graduated'),
    ]
    GENDER_CHOICES = [
        ('MALE', 'Male'),
        ('FEMALE', 'Female'),
        ('OTHER', 'Other'),
    ]

    student_id = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    campus = models.ForeignKey(
        'institution.AcademicInstitution', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='students'
    )
    academic_program = models.ForeignKey(
        'academic.AcademicProgram', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='students'
    )
    major_discipline = models.ForeignKey(
        'academic.MajorDiscipline', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='students'
    )
    year_level = models.PositiveIntegerField(default=1)
    curriculum = models.ForeignKey(
        'curriculum.ProgramCurriculum', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='students'
    )
    table_of_fees_template = models.ForeignKey(
        'accounting.FeeTemplate', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='students'
    )
    scholarship = models.ForeignKey(
        'institution.ScholarshipProvider', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='students'
    )
    student_type = models.CharField(
        max_length=20, choices=STUDENT_TYPE_CHOICES, default='FRESHMEN'
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='ACTIVE'
    )
    email = models.EmailField(blank=True)
    contact_no = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='student_profile'
    )
    clerk_user_id = models.CharField(
        max_length=100, blank=True, db_index=True,
        help_text='Clerk `sub` claim — used by Supabase RLS policies, independent of Django auth_user.id'
    )

    class Meta:
        ordering = ['student_id']

    def __str__(self):
        return f"{self.student_id} — {self.last_name}, {self.first_name}"


class StudentProfile(models.Model):
    """Extended student profile — family, educational, medical, counseling."""
    student = models.OneToOneField(
        Student, on_delete=models.CASCADE, related_name='profile'
    )
    family_background = models.JSONField(
        default=dict, blank=True,
        help_text='Family background information as structured JSON'
    )
    educational_background = models.JSONField(
        default=dict, blank=True,
        help_text='Educational background (schools attended, etc.)'
    )
    medical_records = models.JSONField(
        default=dict, blank=True,
        help_text='Medical records and conditions'
    )
    counseling_records = models.JSONField(
        default=dict, blank=True,
        help_text='Counseling session records'
    )

    class Meta:
        verbose_name = 'Student Profile'

    def __str__(self):
        return f"Profile: {self.student}"
