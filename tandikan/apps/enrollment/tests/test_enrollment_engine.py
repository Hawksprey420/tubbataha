"""
Tests for the 8-rule enrollment validation engine (plan.md Section 2.2).
Each rule is exercised in isolation on top of a passing baseline.
"""

from datetime import timedelta
from decimal import Decimal

from django.test import TestCase

from apps.enrollment.services.enrollment_engine import validate_enrollment
from apps.enrollment.models import EnrollmentRecord, StudentLoad
from apps.accounting.models import ChartOfAccount, StudentLedger, StudentClearance
from apps.curriculum.models import SubjectPrerequisite
from apps.grades.models import GradeFormat, GradePoint, GradeSheet, GradeEntry
from apps.institution.models import AcademicYearTerm

from .fixtures import (
    TODAY, make_term, make_enrollment_period, make_registration_config,
    make_program, make_student, make_subject, make_section, make_faculty,
)


class EnrollmentEngineBaseline(TestCase):
    """Baseline: everything configured so validation passes."""

    def setUp(self):
        self.term = make_term()
        self.period = make_enrollment_period(self.term)
        self.config = make_registration_config(self.term)
        self.program = make_program()
        self.student = make_student(self.program)
        self.subject = make_subject('CS101')
        self.section = make_section(self.subject, self.term)

    def validate(self, sections=None):
        section_ids = [s.pk for s in (sections or [self.section])]
        return validate_enrollment(self.student, self.term, section_ids)


class TestBaselinePasses(EnrollmentEngineBaseline):
    def test_valid_enrollment_is_eligible(self):
        result = self.validate()
        self.assertTrue(result.is_eligible, result.blocking_reasons)
        self.assertEqual(result.blocking_reasons, [])

    def test_no_sections_blocks(self):
        result = validate_enrollment(self.student, self.term, [])
        self.assertFalse(result.is_eligible)


class TestRule1EnrollmentPeriod(EnrollmentEngineBaseline):
    def test_before_period_blocks(self):
        self.period.start_date = TODAY + timedelta(days=1)
        self.period.save()
        result = self.validate()
        self.assertFalse(result.is_eligible)
        self.assertTrue(any('not started' in r for r in result.blocking_reasons))

    def test_after_period_blocks(self):
        self.period.end_date = TODAY - timedelta(days=1)
        self.period.late_enrollment_date = TODAY - timedelta(days=3)
        self.period.save()
        result = self.validate()
        self.assertFalse(result.is_eligible)
        self.assertTrue(any('ended' in r for r in result.blocking_reasons))

    def test_late_enrollment_sets_flag_and_warning(self):
        self.period.late_enrollment_date = TODAY - timedelta(days=1)
        self.period.save()
        result = self.validate()
        self.assertTrue(result.is_eligible)
        self.assertTrue(result.is_late)
        self.assertTrue(any('Late enrollment' in w for w in result.warnings))

    def test_missing_period_blocks(self):
        self.period.delete()
        self.term.refresh_from_db()
        result = self.validate()
        self.assertFalse(result.is_eligible)


class TestRule2Balance(EnrollmentEngineBaseline):
    def _add_balance(self, amount):
        account = ChartOfAccount.objects.create(
            account_code='TUI', account_name='Tuition', account_type='INCOME'
        )
        StudentLedger.objects.create(
            student=self.student, account=account,
            debit=amount, credit=Decimal('0'), balance=amount,
        )

    def test_balance_blocks_when_not_allowed(self):
        self.config.allow_balance_to_register = False
        self.config.save()
        self._add_balance(Decimal('1500'))
        result = self.validate()
        self.assertFalse(result.is_eligible)
        self.assertTrue(any('balance' in r.lower() for r in result.blocking_reasons))

    def test_balance_ignored_when_allowed(self):
        self.config.allow_balance_to_register = True
        self.config.save()
        self._add_balance(Decimal('1500'))
        result = self.validate()
        self.assertTrue(result.is_eligible, result.blocking_reasons)


class TestRule3Clearance(EnrollmentEngineBaseline):
    def _previous_term_enrollment(self):
        prev_term = make_term(academic_year='2025-2026', term='2ND', is_active=False)
        EnrollmentRecord.objects.create(student=self.student, academic_year_term=prev_term)
        return prev_term

    def test_uncleared_previous_term_blocks(self):
        prev_term = self._previous_term_enrollment()
        StudentClearance.objects.create(
            student=self.student, academic_year_term=prev_term, is_cleared=False
        )
        result = self.validate()
        self.assertFalse(result.is_eligible)
        self.assertTrue(any('Not cleared' in r for r in result.blocking_reasons))

    def test_cleared_previous_term_passes(self):
        prev_term = self._previous_term_enrollment()
        StudentClearance.objects.create(
            student=self.student, academic_year_term=prev_term, is_cleared=True
        )
        result = self.validate()
        self.assertTrue(result.is_eligible, result.blocking_reasons)

    def test_missing_clearance_record_warns(self):
        self._previous_term_enrollment()
        result = self.validate()
        self.assertTrue(result.is_eligible)
        self.assertTrue(any('No clearance record' in w for w in result.warnings))

    def test_first_enrollment_skips_check(self):
        result = self.validate()
        self.assertTrue(result.is_eligible)
        self.assertEqual(result.warnings, [])


class TestRule4Prerequisites(EnrollmentEngineBaseline):
    def setUp(self):
        super().setUp()
        self.prereq_subject = make_subject('CS100')
        SubjectPrerequisite.objects.create(
            subject=self.subject, prerequisite=self.prereq_subject
        )

    def _grade_for_prereq(self, remarks):
        prev_term = make_term(academic_year='2025-2026', term='2ND', is_active=False)
        prereq_section = make_section(self.prereq_subject, prev_term, code='CS100-A')
        faculty = make_faculty()
        sheet = GradeSheet.objects.create(
            section=prereq_section, faculty=faculty, academic_year_term=prev_term
        )
        fmt = GradeFormat.objects.create(
            academic_program_classification='UNDERGRADUATE', format_type='1'
        )
        point = GradePoint.objects.create(
            grade_format=fmt, grade_point=Decimal('2.0'), remarks=remarks
        )
        GradeEntry.objects.create(grade_sheet=sheet, student=self.student, grade_point=point)

    def test_missing_prerequisite_blocks(self):
        result = self.validate()
        self.assertFalse(result.is_eligible)
        self.assertTrue(any('Prerequisite not met' in r for r in result.blocking_reasons))

    def test_passing_grade_satisfies_prerequisite(self):
        self._grade_for_prereq('Passed')
        result = self.validate()
        self.assertTrue(result.is_eligible, result.blocking_reasons)

    def test_failed_grade_does_not_satisfy(self):
        self._grade_for_prereq('Failed')
        result = self.validate()
        self.assertFalse(result.is_eligible)


class TestRule5ScheduleConflict(EnrollmentEngineBaseline):
    def test_overlapping_existing_load_blocks(self):
        from datetime import time
        enrollment = EnrollmentRecord.objects.create(
            student=self.student, academic_year_term=self.term
        )
        existing_subject = make_subject('CS102')
        existing_section = make_section(
            existing_subject, self.term, code='CS102-A',
            schedule_day='MWF',
            schedule_time_start=time(8, 30), schedule_time_end=time(9, 30),
        )
        StudentLoad.objects.create(
            enrollment=enrollment, section=existing_section, status='ACTIVE'
        )
        result = self.validate()  # baseline section is MWF 8:00-9:00 → overlaps
        self.assertFalse(result.is_eligible)
        self.assertTrue(any('Schedule conflict' in r for r in result.blocking_reasons))

    def test_disjoint_days_pass(self):
        from datetime import time
        enrollment = EnrollmentRecord.objects.create(
            student=self.student, academic_year_term=self.term
        )
        existing_subject = make_subject('CS102')
        existing_section = make_section(
            existing_subject, self.term, code='CS102-A',
            schedule_day='TTh',
            schedule_time_start=time(8, 0), schedule_time_end=time(9, 0),
        )
        StudentLoad.objects.create(
            enrollment=enrollment, section=existing_section, status='ACTIVE'
        )
        result = self.validate()
        self.assertTrue(result.is_eligible, result.blocking_reasons)

    def test_conflict_within_new_selection_blocks(self):
        from datetime import time
        other_subject = make_subject('CS103')
        other_section = make_section(
            other_subject, self.term, code='CS103-A',
            schedule_day='MWF',
            schedule_time_start=time(8, 30), schedule_time_end=time(9, 30),
        )
        result = self.validate([self.section, other_section])
        self.assertFalse(result.is_eligible)


class TestRule6ClassSize(EnrollmentEngineBaseline):
    def test_full_section_blocks(self):
        self.section.current_enrollment_count = self.subject.max_class_size
        self.section.save()
        result = self.validate()
        self.assertFalse(result.is_eligible)
        self.assertTrue(any('Class full' in r for r in result.blocking_reasons))


class TestRule7UnitLoad(EnrollmentEngineBaseline):
    def test_exceeding_normal_load_blocks(self):
        self.program.normal_load_per_term = 3
        self.program.save()
        extra_subject = make_subject('CS104', academic_units=Decimal('3'))
        from datetime import time
        extra_section = make_section(
            extra_subject, self.term, code='CS104-A',
            schedule_day='TTh',
            schedule_time_start=time(10, 0), schedule_time_end=time(11, 0),
        )
        result = self.validate([self.section, extra_section])  # 6 units > 3
        self.assertFalse(result.is_eligible)
        self.assertTrue(any('Unit load exceeded' in r for r in result.blocking_reasons))


class TestRule8ReservationFee(EnrollmentEngineBaseline):
    def test_unpaid_reservation_fee_warns(self):
        self.config.charge_reservation_fee = True
        self.config.reservation_fee_amount = Decimal('500')
        self.config.save()
        result = self.validate()
        self.assertTrue(result.is_eligible)  # warning, not block
        self.assertTrue(any('Reservation fee' in w for w in result.warnings))

    def test_paid_reservation_fee_no_warning(self):
        from apps.cashier.models import Payment
        self.config.charge_reservation_fee = True
        self.config.reservation_fee_amount = Decimal('500')
        self.config.save()
        Payment.objects.create(
            student=self.student, academic_year_term=self.term,
            amount=Decimal('500'), payment_method='CASH',
        )
        result = self.validate()
        self.assertTrue(result.is_eligible)
        self.assertFalse(any('Reservation fee' in w for w in result.warnings))
