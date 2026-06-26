"""
Phase 2 — Enrollment Validation Engine
Implements all 8 validation rules from plan.md Section 2.2 in strict order.

Rules (enforced in order):
  1. ENROLLMENT PERIOD CHECK
  2. BALANCE CHECK (conditional on RegistrationConfig)
  3. CLEARANCE CHECK (previous term)
  4. PREREQUISITE CHECK (per subject, grade-based)
  5. SCHEDULE CONFLICT CHECK
  6. CLASS SIZE CHECK
  7. UNIT LOAD CHECK
  8. RESERVATION FEE CHECK (conditional on RegistrationConfig)
"""

import re
from datetime import date
from decimal import Decimal
from typing import List, Tuple, Optional

from django.db.models import Sum


class EnrollmentValidationResult:
    """Result of enrollment validation."""

    def __init__(self):
        self.is_eligible = True
        self.blocking_reasons: List[str] = []
        self.warnings: List[str] = []
        self.is_late = False

    def add_block(self, reason: str):
        self.is_eligible = False
        self.blocking_reasons.append(reason)

    def add_warning(self, warning: str):
        self.warnings.append(warning)


def validate_enrollment(student, academic_year_term, section_ids: List[int]) -> EnrollmentValidationResult:
    """
    Run all 8 enrollment validation rules in order.
    Returns an EnrollmentValidationResult with blocking reasons and warnings.
    """
    from apps.sections.models import ClassSection
    from apps.enrollment.models import EnrollmentRecord, StudentLoad

    result = EnrollmentValidationResult()
    sections = ClassSection.objects.filter(pk__in=section_ids).select_related('subject')

    if not sections.exists():
        result.add_block('No valid sections selected.')
        return result

    # ── Rule 1: ENROLLMENT PERIOD CHECK ──
    result = _check_enrollment_period(academic_year_term, result)

    # ── Rule 2: BALANCE CHECK ──
    result = _check_balance(student, academic_year_term, result)

    # ── Rule 3: CLEARANCE CHECK ──
    result = _check_clearance(student, academic_year_term, result)

    # ── Rule 4: PREREQUISITE CHECK ──
    result = _check_prerequisites(student, sections, result)

    # ── Rule 5: SCHEDULE CONFLICT CHECK ──
    result = _check_schedule_conflicts(student, academic_year_term, sections, result)

    # ── Rule 6: CLASS SIZE CHECK ──
    result = _check_class_size(sections, result)

    # ── Rule 7: UNIT LOAD CHECK ──
    result = _check_unit_load(student, academic_year_term, sections, result)

    # ── Rule 8: RESERVATION FEE CHECK ──
    result = _check_reservation_fee(student, academic_year_term, result)

    return result


def _check_enrollment_period(academic_year_term, result: EnrollmentValidationResult) -> EnrollmentValidationResult:
    """Rule 1: Check if current date is within enrollment period."""
    try:
        period = academic_year_term.enrollment_period
        today = date.today()

        if today < period.start_date:
            result.add_block(f'Enrollment period has not started (starts {period.start_date}).')
        elif today > period.end_date:
            result.add_block(f'Enrollment period has ended ({period.end_date}).')
        elif today >= period.late_enrollment_date:
            result.is_late = True
            result.add_warning('Late enrollment — late fee will be charged.')
    except Exception:
        result.add_block('Enrollment period not configured for this term.')

    return result


def _check_balance(student, academic_year_term, result: EnrollmentValidationResult) -> EnrollmentValidationResult:
    """Rule 2: Check student balance (conditional on RegistrationConfig)."""
    from apps.accounting.models import StudentLedger

    try:
        config = academic_year_term.registration_config
        if not config.allow_balance_to_register:
            total_balance = StudentLedger.objects.filter(
                student=student
            ).aggregate(total=Sum('balance'))['total'] or Decimal('0')

            if total_balance > 0:
                result.add_block(f'Outstanding balance of ₱{total_balance}. Must be cleared before enrollment.')
    except Exception:
        pass  # No config = no balance restriction

    return result


def _check_clearance(student, academic_year_term, result: EnrollmentValidationResult) -> EnrollmentValidationResult:
    """Rule 3: Check clearance from previous term."""
    from apps.institution.models import AcademicYearTerm
    from apps.accounting.models import StudentClearance
    from apps.enrollment.models import EnrollmentRecord

    # Find previous term
    previous_enrollments = EnrollmentRecord.objects.filter(
        student=student
    ).exclude(
        academic_year_term=academic_year_term
    ).order_by('-academic_year_term__academic_year', '-academic_year_term__term')

    if previous_enrollments.exists():
        prev_enrollment = previous_enrollments.first()
        clearance = StudentClearance.objects.filter(
            student=student,
            academic_year_term=prev_enrollment.academic_year_term,
        ).first()

        if clearance and not clearance.is_cleared:
            result.add_block(f'Not cleared for previous term ({prev_enrollment.academic_year_term}).')
        elif not clearance:
            result.add_warning('No clearance record found for previous term.')

    return result


def _check_prerequisites(student, sections, result: EnrollmentValidationResult) -> EnrollmentValidationResult:
    """Rule 4: Check prerequisites for each subject."""
    from apps.curriculum.models import SubjectPrerequisite
    from apps.grades.models import GradeEntry

    for section in sections:
        prereqs = SubjectPrerequisite.objects.filter(
            subject=section.subject
        ).select_related('prerequisite')

        for prereq in prereqs:
            # Check if student has a passing grade for the prerequisite
            has_passed = GradeEntry.objects.filter(
                student=student,
                grade_sheet__section__subject=prereq.prerequisite,
                grade_point__isnull=False,
            ).exclude(
                grade_point__remarks__icontains='fail'
            ).exclude(
                grade_point__remarks__icontains='drop'
            ).exists()

            if not has_passed:
                result.add_block(
                    f'Prerequisite not met: {prereq.prerequisite.subject_code} '
                    f'required for {section.subject.subject_code}.'
                )

    return result


def _parse_schedule_days(day_str: str) -> set:
    """Parse day string (e.g., 'MWF', 'TTh') into a set of day codes."""
    if not day_str:
        return set()
    pattern = r'(Su|Th|Sa|M|T|W|F|S)'
    return set(re.findall(pattern, day_str))


def _check_schedule_conflicts(student, academic_year_term, sections, result: EnrollmentValidationResult) -> EnrollmentValidationResult:
    """Rule 5: Check for schedule conflicts."""
    from apps.enrollment.models import EnrollmentRecord, StudentLoad

    # Get existing enrolled sections
    existing_sections = []
    existing_enrollment = EnrollmentRecord.objects.filter(
        student=student, academic_year_term=academic_year_term
    ).first()
    if existing_enrollment:
        existing_loads = StudentLoad.objects.filter(
            enrollment=existing_enrollment, status='ACTIVE'
        ).select_related('section')
        existing_sections = [load.section for load in existing_loads]

    all_sections = list(existing_sections)

    for new_section in sections:
        if not new_section.schedule_day or not new_section.schedule_time_start:
            continue

        new_days = _parse_schedule_days(new_section.schedule_day)

        for existing in all_sections:
            if not existing.schedule_day or not existing.schedule_time_start:
                continue

            existing_days = _parse_schedule_days(existing.schedule_day)

            if new_days & existing_days:  # Day overlap
                if (new_section.schedule_time_start < existing.schedule_time_end and
                        new_section.schedule_time_end > existing.schedule_time_start):
                    result.add_block(
                        f'Schedule conflict: {new_section.subject.subject_code} '
                        f'({new_section.schedule_day} {new_section.schedule_time_start}-{new_section.schedule_time_end}) '
                        f'conflicts with {existing.subject.subject_code} '
                        f'({existing.schedule_day} {existing.schedule_time_start}-{existing.schedule_time_end}).'
                    )

        all_sections.append(new_section)

    return result


def _check_class_size(sections, result: EnrollmentValidationResult) -> EnrollmentValidationResult:
    """Rule 6: Check class capacity."""
    for section in sections:
        if section.current_enrollment_count >= section.subject.max_class_size:
            result.add_block(
                f'Class full: {section.section_code} ({section.subject.subject_code}) '
                f'— {section.current_enrollment_count}/{section.subject.max_class_size}.'
            )

    return result


def _check_unit_load(student, academic_year_term, sections, result: EnrollmentValidationResult) -> EnrollmentValidationResult:
    """Rule 7: Check unit load limit."""
    from apps.enrollment.models import EnrollmentRecord, StudentLoad

    # Get existing units
    existing_units = Decimal('0')
    existing_enrollment = EnrollmentRecord.objects.filter(
        student=student, academic_year_term=academic_year_term
    ).first()
    if existing_enrollment:
        existing_loads = StudentLoad.objects.filter(
            enrollment=existing_enrollment, status='ACTIVE'
        ).select_related('section__subject')
        existing_units = sum(
            load.section.subject.academic_units for load in existing_loads
        )

    # Calculate new units
    new_units = sum(s.subject.academic_units for s in sections)
    total_units = existing_units + new_units

    if student.academic_program:
        max_load = student.academic_program.normal_load_per_term
        if total_units > max_load:
            result.add_block(
                f'Unit load exceeded: {total_units} units requested, '
                f'maximum is {max_load} per term.'
            )

    return result


def _check_reservation_fee(student, academic_year_term, result: EnrollmentValidationResult) -> EnrollmentValidationResult:
    """Rule 8: Check reservation fee payment."""
    from apps.cashier.models import Payment

    try:
        config = academic_year_term.registration_config
        if config.charge_reservation_fee and config.reservation_fee_amount > 0:
            has_reservation = Payment.objects.filter(
                student=student,
                academic_year_term=academic_year_term,
                amount__gte=config.reservation_fee_amount,
            ).exists()

            if not has_reservation:
                result.add_warning(
                    f'Reservation fee of ₱{config.reservation_fee_amount} required before COR issuance.'
                )
    except Exception:
        pass

    return result
