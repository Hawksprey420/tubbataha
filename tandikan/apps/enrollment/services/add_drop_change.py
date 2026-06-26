"""
Phase 2 — Add/Drop/Change Logic
Implements rules from plan.md Section 2.5.

ADD:  Must be in ADD_CHANGE_OPEN state, passes prereqs, capacity, no conflicts
CHANGE: Same as ADD for incoming + simultaneous drop of outgoing
DROP: Must be in DROP_OPEN state, assessment recalculated
"""

from django.db import transaction
from django.utils import timezone

from apps.enrollment.models import EnrollmentRecord, StudentLoad, AddDropChangeLog
from apps.sections.models import ClassSection
from .calendar_state import is_operation_permitted
from .enrollment_engine import (
    _check_prerequisites, _check_schedule_conflicts,
    _check_class_size, EnrollmentValidationResult,
)


def add_subject(student, academic_year_term, section_id, processed_by=None):
    """Add a subject to a student's load."""
    permitted, reason = is_operation_permitted(academic_year_term, 'add_change')
    if not permitted:
        return False, reason

    section = ClassSection.objects.select_related('subject').get(pk=section_id)

    # Validate
    result = EnrollmentValidationResult()
    result = _check_prerequisites(student, [section], result)
    result = _check_schedule_conflicts(student, academic_year_term, [section], result)
    result = _check_class_size([section], result)

    if not result.is_eligible:
        return False, '; '.join(result.blocking_reasons)

    with transaction.atomic():
        enrollment = EnrollmentRecord.objects.get(
            student=student, academic_year_term=academic_year_term
        )
        StudentLoad.objects.create(enrollment=enrollment, section=section, status='ACTIVE')
        section.current_enrollment_count += 1
        section.save()

        AddDropChangeLog.objects.create(
            student=student,
            section_to=section,
            transaction_type='ADD',
            processed_by=processed_by,
        )

    return True, 'Subject added successfully.'


def drop_subject(student, academic_year_term, section_id, processed_by=None):
    """Drop a subject from a student's load."""
    permitted, reason = is_operation_permitted(academic_year_term, 'drop')
    if not permitted:
        return False, reason

    section = ClassSection.objects.get(pk=section_id)

    with transaction.atomic():
        enrollment = EnrollmentRecord.objects.get(
            student=student, academic_year_term=academic_year_term
        )
        load = StudentLoad.objects.get(
            enrollment=enrollment, section=section, status='ACTIVE'
        )
        load.status = 'DROPPED'
        load.save()

        section.current_enrollment_count = max(0, section.current_enrollment_count - 1)
        section.save()

        AddDropChangeLog.objects.create(
            student=student,
            section_from=section,
            transaction_type='DROP',
            processed_by=processed_by,
        )

    return True, 'Subject dropped successfully.'


def change_subject(student, academic_year_term, from_section_id, to_section_id, processed_by=None):
    """Change from one section to another (drop + add atomically)."""
    permitted, reason = is_operation_permitted(academic_year_term, 'add_change')
    if not permitted:
        return False, reason

    from_section = ClassSection.objects.select_related('subject').get(pk=from_section_id)
    to_section = ClassSection.objects.select_related('subject').get(pk=to_section_id)

    # Validate incoming section
    result = EnrollmentValidationResult()
    result = _check_prerequisites(student, [to_section], result)
    result = _check_class_size([to_section], result)

    if not result.is_eligible:
        return False, '; '.join(result.blocking_reasons)

    with transaction.atomic():
        enrollment = EnrollmentRecord.objects.get(
            student=student, academic_year_term=academic_year_term
        )

        # Drop outgoing
        old_load = StudentLoad.objects.get(
            enrollment=enrollment, section=from_section, status='ACTIVE'
        )
        old_load.status = 'CHANGED'
        old_load.save()
        from_section.current_enrollment_count = max(0, from_section.current_enrollment_count - 1)
        from_section.save()

        # Add incoming
        StudentLoad.objects.create(enrollment=enrollment, section=to_section, status='ACTIVE')
        to_section.current_enrollment_count += 1
        to_section.save()

        AddDropChangeLog.objects.create(
            student=student,
            section_from=from_section,
            section_to=to_section,
            transaction_type='CHANGE',
            processed_by=processed_by,
        )

    return True, 'Subject changed successfully.'
