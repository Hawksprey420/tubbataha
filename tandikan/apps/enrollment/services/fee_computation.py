"""
Phase 2 — Fee Computation Engine
Implements both fee modes from plan.md Section 2.3.

Mode A — Per-Unit:
  tuition = sum(subject.academic_units × fee_template_entry.amount)
  lab     = sum(subject.lab_units × lab_fee_rate)  [if configured]
  misc    = sum(miscellaneous fee entries)
  reservation, late_fee, special_fees, scholarship applied

Mode B — Flat Rate:
  total = flat_rate + misc + reservation + late - scholarship
"""

from decimal import Decimal
from typing import List, Optional

from apps.accounting.models import (
    Assessment, AssessmentLineItem, FeeTemplate, FeeTemplateEntry,
    SubjectSpecialFee, ScholarGrant,
)
from apps.institution.models import RegistrationConfig
from apps.sections.models import ClassSection


def compute_assessment(student, academic_year_term, sections: List[ClassSection], is_late: bool = False) -> Assessment:
    """
    Compute and create/update assessment for a student's enrollment.
    Automatically selects per-unit or flat-rate mode based on FeeTemplate.
    """
    # Find applicable fee template
    fee_template = FeeTemplate.objects.filter(
        academic_program=student.academic_program,
        year_level=student.year_level,
        academic_year_term=academic_year_term,
    ).first()

    if fee_template and fee_template.is_flat_rate:
        return _compute_flat_rate(student, academic_year_term, sections, fee_template, is_late)
    else:
        return _compute_per_unit(student, academic_year_term, sections, fee_template, is_late)


def _compute_per_unit(student, academic_year_term, sections, fee_template, is_late) -> Assessment:
    """Mode A — Per-Unit fee computation."""
    line_items = []
    total = Decimal('0')

    # 1. Tuition fee (per unit)
    tuition_fee = Decimal('0')
    for section in sections:
        subject = section.subject
        if fee_template:
            entry = FeeTemplateEntry.objects.filter(
                template=fee_template,
                subject=subject,
            ).first()
            if entry:
                tuition_fee += subject.academic_units * entry.amount
            else:
                # Default tuition rate per unit
                tuition_fee += subject.academic_units * Decimal('500')
        else:
            tuition_fee += subject.academic_units * Decimal('500')

    if tuition_fee > 0:
        line_items.append(('Tuition Fee', tuition_fee))
        total += tuition_fee

    # 2. Lab fee
    try:
        config = academic_year_term.registration_config
        if config.charge_lab_fee_on_lab_units:
            lab_fee = Decimal('0')
            for section in sections:
                lab_fee += section.subject.lab_units * config.lab_fee_rate
            if lab_fee > 0:
                line_items.append(('Laboratory Fee', lab_fee))
                total += lab_fee
    except RegistrationConfig.DoesNotExist:
        pass

    # 3. Miscellaneous fees (non-subject entries in fee template)
    if fee_template:
        misc_entries = FeeTemplateEntry.objects.filter(
            template=fee_template,
            subject__isnull=True,
        )
        for entry in misc_entries:
            desc = entry.account.account_name if entry.account else 'Misc Fee'
            line_items.append((desc, entry.amount))
            total += entry.amount

    # 4. Special fees per subject
    for section in sections:
        special_fees = SubjectSpecialFee.objects.filter(
            subject=section.subject,
            academic_year_term=academic_year_term,
        )
        for sf in special_fees:
            desc = f'Special Fee: {section.subject.subject_code} — {sf.account.account_name}'
            line_items.append((desc, sf.amount))
            total += sf.amount

    # 5. Reservation fee
    try:
        config = academic_year_term.registration_config
        if config.charge_reservation_fee and config.reservation_fee_amount > 0:
            line_items.append(('Reservation Fee', config.reservation_fee_amount))
            total += config.reservation_fee_amount
    except RegistrationConfig.DoesNotExist:
        pass

    # 6. Late enrollment fee
    if is_late:
        try:
            config = academic_year_term.registration_config
            if config.charge_late_enrollment_fee and config.late_enrollment_fee_amount > 0:
                line_items.append(('Late Enrollment Fee', config.late_enrollment_fee_amount))
                total += config.late_enrollment_fee_amount
        except RegistrationConfig.DoesNotExist:
            pass

    # 7. Scholarship deduction
    scholarship_amount = Decimal('0')
    grants = ScholarGrant.objects.filter(
        student=student,
        academic_year_term=academic_year_term,
        status='ACTIVE',
    )
    for grant in grants:
        scholarship_amount += grant.amount

    if scholarship_amount > 0:
        line_items.append(('Scholarship Deduction', -scholarship_amount))
        total -= scholarship_amount

    # Create or update assessment
    return _save_assessment(student, academic_year_term, total, line_items)


def _compute_flat_rate(student, academic_year_term, sections, fee_template, is_late) -> Assessment:
    """Mode B — Flat Rate fee computation."""
    line_items = []
    total = Decimal('0')

    # 1. Flat rate
    line_items.append(('Flat Rate Tuition', fee_template.flat_rate_amount))
    total += fee_template.flat_rate_amount

    # 2. Miscellaneous fees
    misc_entries = FeeTemplateEntry.objects.filter(
        template=fee_template,
        subject__isnull=True,
    )
    for entry in misc_entries:
        desc = entry.account.account_name if entry.account else 'Misc Fee'
        line_items.append((desc, entry.amount))
        total += entry.amount

    # 3. Reservation fee
    try:
        config = academic_year_term.registration_config
        if config.charge_reservation_fee and config.reservation_fee_amount > 0:
            line_items.append(('Reservation Fee', config.reservation_fee_amount))
            total += config.reservation_fee_amount
    except RegistrationConfig.DoesNotExist:
        pass

    # 4. Late fee
    if is_late:
        try:
            config = academic_year_term.registration_config
            if config.charge_late_enrollment_fee and config.late_enrollment_fee_amount > 0:
                line_items.append(('Late Enrollment Fee', config.late_enrollment_fee_amount))
                total += config.late_enrollment_fee_amount
        except RegistrationConfig.DoesNotExist:
            pass

    # 5. Scholarship deduction
    scholarship_amount = Decimal('0')
    grants = ScholarGrant.objects.filter(
        student=student,
        academic_year_term=academic_year_term,
        status='ACTIVE',
    )
    for grant in grants:
        scholarship_amount += grant.amount

    if scholarship_amount > 0:
        line_items.append(('Scholarship Deduction', -scholarship_amount))
        total -= scholarship_amount

    return _save_assessment(student, academic_year_term, total, line_items)


def _save_assessment(student, academic_year_term, total, line_items) -> Assessment:
    """Create/update assessment and line items."""
    assessment, _ = Assessment.objects.update_or_create(
        student=student,
        academic_year_term=academic_year_term,
        defaults={'total_amount': max(total, Decimal('0'))},
    )

    # Clear existing line items and recreate
    AssessmentLineItem.objects.filter(assessment=assessment).delete()

    for description, amount in line_items:
        AssessmentLineItem.objects.create(
            assessment=assessment,
            account=None,  # Will be linked when chart of accounts is populated
            amount=amount,
            description=description,
        )

    return assessment
