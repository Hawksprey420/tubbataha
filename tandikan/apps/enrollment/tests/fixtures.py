"""
Shared test fixtures for Phase 2 engine tests.
Builders return saved model instances with sensible defaults, overridable per test.
"""

from datetime import date, time, timedelta
from decimal import Decimal

from apps.institution.models import (
    AcademicInstitution, AcademicYearTerm, EnrollmentPeriod,
    AddDropChangePeriod, GradeEncodingPeriod, RegistrationConfig,
)
from apps.academic.models import College, AcademicProgram
from apps.curriculum.models import Subject
from apps.people.models import Employee, Faculty, Student
from apps.sections.models import ClassSection

TODAY = date.today()


def make_term(**overrides):
    defaults = {'academic_year': '2026-2027', 'term': '1ST', 'is_active': True}
    defaults.update(overrides)
    return AcademicYearTerm.objects.create(**defaults)


def make_enrollment_period(term, **overrides):
    """Default: enrollment open today, late date in the future."""
    defaults = {
        'academic_year_term': term,
        'start_date': TODAY - timedelta(days=5),
        'end_date': TODAY + timedelta(days=10),
        'late_enrollment_date': TODAY + timedelta(days=7),
    }
    defaults.update(overrides)
    return EnrollmentPeriod.objects.create(**defaults)


def make_adc_period(term, **overrides):
    """Default: add/change open today, drop window after."""
    defaults = {
        'academic_year_term': term,
        'add_change_start': TODAY - timedelta(days=2),
        'add_change_end': TODAY + timedelta(days=5),
        'drop_start': TODAY + timedelta(days=6),
        'drop_end': TODAY + timedelta(days=12),
    }
    defaults.update(overrides)
    return AddDropChangePeriod.objects.create(**defaults)


def make_grade_encoding_period(term, **overrides):
    defaults = {
        'academic_year_term': term,
        'encoding_start': TODAY + timedelta(days=60),
        'encoding_end': TODAY + timedelta(days=75),
    }
    defaults.update(overrides)
    return GradeEncodingPeriod.objects.create(**defaults)


def make_registration_config(term, **overrides):
    defaults = {
        'academic_year_term': term,
        'allow_balance_to_register': True,
        'charge_reservation_fee': False,
        'reservation_fee_amount': Decimal('0'),
        'charge_late_enrollment_fee': True,
        'late_enrollment_fee_amount': Decimal('300'),
        'charge_lab_fee_on_lab_units': True,
        'lab_fee_rate': Decimal('150'),
        'revision_fee_amount': Decimal('50'),
    }
    defaults.update(overrides)
    return RegistrationConfig.objects.create(**defaults)


def make_program(**overrides):
    campus, _ = AcademicInstitution.objects.get_or_create(
        campus_code='MAIN', defaults={'campus_name': 'Main Campus'}
    )
    college, _ = College.objects.get_or_create(
        college_code='CS', defaults={'college_name': 'College of Sciences', 'campus': campus}
    )
    defaults = {
        'program_code': 'BSCS',
        'program_name': 'BS Computer Science',
        'college': college,
        'normal_load_per_term': 21,
    }
    defaults.update(overrides)
    return AcademicProgram.objects.create(**defaults)


def make_student(program=None, **overrides):
    defaults = {
        'student_id': '2026-00001',
        'first_name': 'Juan',
        'last_name': 'Dela Cruz',
        'academic_program': program or make_program(),
        'year_level': 1,
    }
    defaults.update(overrides)
    return Student.objects.create(**defaults)


def make_subject(code='CS101', **overrides):
    defaults = {
        'subject_code': code,
        'subject_title': f'Subject {code}',
        'academic_units': Decimal('3'),
        'lab_units': Decimal('0'),
        'max_class_size': 50,
    }
    defaults.update(overrides)
    return Subject.objects.create(**defaults)


def make_section(subject, term, code=None, **overrides):
    defaults = {
        'section_code': code or f'{subject.subject_code}-A',
        'subject': subject,
        'academic_year_term': term,
        'schedule_day': 'MWF',
        'schedule_time_start': time(8, 0),
        'schedule_time_end': time(9, 0),
        'current_enrollment_count': 0,
    }
    defaults.update(overrides)
    return ClassSection.objects.create(**defaults)


def make_faculty(**overrides):
    defaults = {
        'employee_id': 'EMP-001',
        'first_name': 'Maria',
        'last_name': 'Santos',
        'role': 'FACULTY',
    }
    defaults.update(overrides)
    employee = Employee.objects.create(**defaults)
    return Faculty.objects.create(employee=employee)
