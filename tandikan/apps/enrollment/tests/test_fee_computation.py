"""
Tests for the fee computation engine (plan.md Section 2.3).
Covers Mode A (per-unit) and Mode B (flat rate), all adjustments.
"""

from decimal import Decimal

from django.test import TestCase

from apps.enrollment.services.fee_computation import compute_assessment
from apps.accounting.models import (
    ChartOfAccount, FeeTemplate, FeeTemplateEntry, SubjectSpecialFee,
    ScholarGrant, AssessmentLineItem,
)
from apps.institution.models import ScholarshipProvider

from .fixtures import (
    make_term, make_registration_config, make_program,
    make_student, make_subject, make_section,
)


class FeeComputationBase(TestCase):
    def setUp(self):
        self.term = make_term()
        self.config = make_registration_config(
            self.term,
            charge_reservation_fee=False,
            charge_lab_fee_on_lab_units=True,
            lab_fee_rate=Decimal('150'),
        )
        self.program = make_program()
        self.student = make_student(self.program)
        self.subject = make_subject('CS101', academic_units=Decimal('3'))
        self.section = make_section(self.subject, self.term)
        self.account = ChartOfAccount.objects.create(
            account_code='TUI', account_name='Tuition Fee', account_type='INCOME'
        )

    def line_descriptions(self, assessment):
        return [li.description for li in AssessmentLineItem.objects.filter(assessment=assessment)]


class TestPerUnitMode(FeeComputationBase):
    def test_default_rate_without_template(self):
        assessment = compute_assessment(self.student, self.term, [self.section])
        # 3 units × default ₱500 = ₱1500
        self.assertEqual(assessment.total_amount, Decimal('1500'))

    def test_template_entry_rate(self):
        template = FeeTemplate.objects.create(
            template_code='T1', academic_program=self.program,
            year_level=1, academic_year_term=self.term,
        )
        FeeTemplateEntry.objects.create(
            template=template, subject=self.subject,
            account=self.account, amount=Decimal('600'),
        )
        assessment = compute_assessment(self.student, self.term, [self.section])
        # 3 units × ₱600 = ₱1800
        self.assertEqual(assessment.total_amount, Decimal('1800'))

    def test_lab_fee_added_for_lab_units(self):
        self.subject.lab_units = Decimal('1')
        self.subject.save()
        assessment = compute_assessment(self.student, self.term, [self.section])
        # tuition 1500 + lab 1 × 150 = 1650
        self.assertEqual(assessment.total_amount, Decimal('1650'))
        self.assertIn('Laboratory Fee', self.line_descriptions(assessment))

    def test_misc_fees_from_template(self):
        template = FeeTemplate.objects.create(
            template_code='T1', academic_program=self.program,
            year_level=1, academic_year_term=self.term,
        )
        misc_account = ChartOfAccount.objects.create(
            account_code='MISC', account_name='Library Fee', account_type='INCOME'
        )
        FeeTemplateEntry.objects.create(
            template=template, subject=None,
            account=misc_account, amount=Decimal('250'),
        )
        assessment = compute_assessment(self.student, self.term, [self.section])
        # tuition (default 1500) + misc 250
        self.assertEqual(assessment.total_amount, Decimal('1750'))
        self.assertIn('Library Fee', self.line_descriptions(assessment))

    def test_special_fees_per_subject(self):
        SubjectSpecialFee.objects.create(
            subject=self.subject, account=self.account,
            academic_year_term=self.term, amount=Decimal('400'),
        )
        assessment = compute_assessment(self.student, self.term, [self.section])
        self.assertEqual(assessment.total_amount, Decimal('1900'))

    def test_reservation_fee(self):
        self.config.charge_reservation_fee = True
        self.config.reservation_fee_amount = Decimal('500')
        self.config.save()
        assessment = compute_assessment(self.student, self.term, [self.section])
        self.assertEqual(assessment.total_amount, Decimal('2000'))
        self.assertIn('Reservation Fee', self.line_descriptions(assessment))

    def test_late_fee_applied_when_late(self):
        assessment = compute_assessment(self.student, self.term, [self.section], is_late=True)
        # tuition 1500 + late 300
        self.assertEqual(assessment.total_amount, Decimal('1800'))
        self.assertIn('Late Enrollment Fee', self.line_descriptions(assessment))

    def test_scholarship_deduction(self):
        provider = ScholarshipProvider.objects.create(code='CHED', name='CHED Scholarship')
        ScholarGrant.objects.create(
            student=self.student, provider=provider,
            academic_year_term=self.term, amount=Decimal('1000'), status='ACTIVE',
        )
        assessment = compute_assessment(self.student, self.term, [self.section])
        self.assertEqual(assessment.total_amount, Decimal('500'))
        self.assertIn('Scholarship Deduction', self.line_descriptions(assessment))

    def test_total_never_negative(self):
        provider = ScholarshipProvider.objects.create(code='FULL', name='Full Ride')
        ScholarGrant.objects.create(
            student=self.student, provider=provider,
            academic_year_term=self.term, amount=Decimal('99999'), status='ACTIVE',
        )
        assessment = compute_assessment(self.student, self.term, [self.section])
        self.assertEqual(assessment.total_amount, Decimal('0'))

    def test_recompute_replaces_line_items(self):
        compute_assessment(self.student, self.term, [self.section])
        assessment = compute_assessment(self.student, self.term, [self.section])
        items = AssessmentLineItem.objects.filter(assessment=assessment)
        self.assertEqual(items.count(), 1)  # only Tuition Fee, not duplicated


class TestFlatRateMode(FeeComputationBase):
    def setUp(self):
        super().setUp()
        self.template = FeeTemplate.objects.create(
            template_code='FLAT1', academic_program=self.program,
            year_level=1, academic_year_term=self.term,
            is_flat_rate=True, flat_rate_amount=Decimal('8000'),
        )

    def test_flat_rate_total(self):
        assessment = compute_assessment(self.student, self.term, [self.section])
        self.assertEqual(assessment.total_amount, Decimal('8000'))
        self.assertIn('Flat Rate Tuition', self.line_descriptions(assessment))

    def test_flat_rate_with_misc_and_late(self):
        misc_account = ChartOfAccount.objects.create(
            account_code='MISC', account_name='Athletics Fee', account_type='INCOME'
        )
        FeeTemplateEntry.objects.create(
            template=self.template, subject=None,
            account=misc_account, amount=Decimal('200'),
        )
        assessment = compute_assessment(self.student, self.term, [self.section], is_late=True)
        # 8000 + 200 + 300 late
        self.assertEqual(assessment.total_amount, Decimal('8500'))

    def test_flat_rate_with_scholarship(self):
        provider = ScholarshipProvider.objects.create(code='CHED', name='CHED Scholarship')
        ScholarGrant.objects.create(
            student=self.student, provider=provider,
            academic_year_term=self.term, amount=Decimal('3000'), status='ACTIVE',
        )
        assessment = compute_assessment(self.student, self.term, [self.section])
        self.assertEqual(assessment.total_amount, Decimal('5000'))
