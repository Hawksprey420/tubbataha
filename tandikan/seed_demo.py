"""One-off demo data seed for manual V4-V7 verification. Not part of the app; safe to delete after use."""
from datetime import date, time, timedelta
from decimal import Decimal

from apps.institution.models import (
    AcademicInstitution, AcademicYearTerm, EnrollmentPeriod,
    AddDropChangePeriod, GradeEncodingPeriod, RegistrationConfig,
)
from apps.academic.models import College, AcademicProgram
from apps.curriculum.models import Subject, ProgramCurriculum, CourseOutlineEntry
from apps.people.models import Employee, Faculty, Student
from apps.sections.models import ClassSection
from apps.grades.models import GradeFormat, GradePoint, GradeSheet, GradeEntry
from apps.accounting.models import ChartOfAccount, Assessment, AssessmentLineItem
from apps.cashier.models import Payment

TODAY = date.today()

campus, _ = AcademicInstitution.objects.get_or_create(
    campus_code='MAIN', defaults={'campus_name': 'Main Campus'}
)
college, _ = College.objects.get_or_create(
    college_code='CS', defaults={'college_name': 'College of Sciences', 'campus': campus}
)
program, _ = AcademicProgram.objects.get_or_create(
    program_code='BSCS', defaults={'program_name': 'BS Computer Science', 'college': college, 'normal_load_per_term': 21}
)

term, _ = AcademicYearTerm.objects.get_or_create(
    academic_year='2026-2027', term='1ST', defaults={'is_active': True}
)
if not term.is_active:
    term.is_active = True
    term.save()

EnrollmentPeriod.objects.get_or_create(
    academic_year_term=term,
    defaults={
        'start_date': TODAY - timedelta(days=5),
        'end_date': TODAY + timedelta(days=10),
        'late_enrollment_date': TODAY + timedelta(days=7),
    },
)
AddDropChangePeriod.objects.get_or_create(
    academic_year_term=term,
    defaults={
        'add_change_start': TODAY - timedelta(days=2),
        'add_change_end': TODAY + timedelta(days=5),
        'drop_start': TODAY + timedelta(days=6),
        'drop_end': TODAY + timedelta(days=12),
    },
)
GradeEncodingPeriod.objects.get_or_create(
    academic_year_term=term,
    defaults={
        'encoding_start': TODAY + timedelta(days=60),
        'encoding_end': TODAY + timedelta(days=75),
    },
)
RegistrationConfig.objects.get_or_create(
    academic_year_term=term,
    defaults={
        'allow_balance_to_register': True,
        'charge_reservation_fee': False,
        'reservation_fee_amount': Decimal('0'),
        'charge_late_enrollment_fee': True,
        'late_enrollment_fee_amount': Decimal('300'),
        'charge_lab_fee_on_lab_units': True,
        'lab_fee_rate': Decimal('150'),
        'revision_fee_amount': Decimal('50'),
    },
)

curriculum, _ = ProgramCurriculum.objects.get_or_create(
    curriculum_code='BSCS-2026', defaults={'academic_program': program, 'is_active': True}
)

cs101, _ = Subject.objects.get_or_create(
    subject_code='CS101', defaults={'subject_title': 'Introduction to Computing', 'academic_units': Decimal('3'), 'lab_units': Decimal('1'), 'max_class_size': 50}
)
cs102, _ = Subject.objects.get_or_create(
    subject_code='CS102', defaults={'subject_title': 'Data Structures and Algorithms', 'academic_units': Decimal('3'), 'lab_units': Decimal('1'), 'max_class_size': 50}
)

CourseOutlineEntry.objects.get_or_create(curriculum=curriculum, subject=cs101, defaults={'year_level': 1, 'term': '1ST'})
CourseOutlineEntry.objects.get_or_create(curriculum=curriculum, subject=cs102, defaults={'year_level': 1, 'term': '1ST'})

student, _ = Student.objects.get_or_create(
    student_id='2024-00001',
    defaults={
        'first_name': 'Juan', 'last_name': 'Dela Cruz',
        'academic_program': program, 'curriculum': curriculum, 'year_level': 1,
        'email': 'juan.delacruz@example.com',
    },
)
if not student.curriculum_id:
    student.curriculum = curriculum
    student.save()

section_a, _ = ClassSection.objects.get_or_create(
    section_code='CS101-A', subject=cs101, academic_year_term=term,
    defaults={'schedule_day': 'MWF', 'schedule_time_start': time(8, 0), 'schedule_time_end': time(9, 0), 'current_enrollment_count': 0},
)
section_b, _ = ClassSection.objects.get_or_create(
    section_code='CS102-A', subject=cs102, academic_year_term=term,
    defaults={'schedule_day': 'TTH', 'schedule_time_start': time(10, 0), 'schedule_time_end': time(11, 30), 'current_enrollment_count': 0},
)

employee, _ = Employee.objects.get_or_create(
    employee_id='EMP-001', defaults={'first_name': 'Maria', 'last_name': 'Santos', 'role': 'FACULTY'}
)
faculty, _ = Faculty.objects.get_or_create(employee=employee)

grade_format, _ = GradeFormat.objects.get_or_create(
    academic_program_classification='UNDERGRADUATE', format_type='1'
)
passing_point, _ = GradePoint.objects.get_or_create(
    grade_format=grade_format, grade_point=Decimal('1.5'),
    defaults={'letter_grade': '', 'description': 'Very Good', 'remarks': 'Passed'},
)

grade_sheet, _ = GradeSheet.objects.get_or_create(
    section=section_a, academic_year_term=term, faculty=faculty,
    defaults={'is_submitted': True},
)
GradeEntry.objects.get_or_create(
    grade_sheet=grade_sheet, student=student, defaults={'grade_point': passing_point}
)

account, _ = ChartOfAccount.objects.get_or_create(
    account_code='4001', defaults={'account_name': 'Tuition Fee', 'account_type': 'INCOME'}
)
account2, _ = ChartOfAccount.objects.get_or_create(
    account_code='4002', defaults={'account_name': 'Miscellaneous Fee', 'account_type': 'INCOME'}
)

assessment, created_assessment = Assessment.objects.get_or_create(
    student=student, academic_year_term=term, defaults={'total_amount': Decimal('25000'), 'is_finalized': True}
)
if created_assessment:
    AssessmentLineItem.objects.create(assessment=assessment, account=account, amount=Decimal('20000'), description='Tuition Fee')
    AssessmentLineItem.objects.create(assessment=assessment, account=account2, amount=Decimal('5000'), description='Miscellaneous Fee')

if not Payment.objects.filter(student=student).exists():
    Payment.objects.create(
        student=student, academic_year_term=term, amount=Decimal('10000'),
        payment_method='CASH', reference_no='OR-0001', received_by=employee,
    )

print('Seed complete.')
print('Student:', student.student_id, student.first_name, student.last_name)
print('Active term:', term)
print('Assessment total:', assessment.total_amount)
print('Total paid:', Payment.objects.filter(student=student).count())
