"""
Tests for the CAT ranking formula (plan.md Section 2.6).
CAT = (Average_Exam × exam_weight) + (GWA × gwa_weight)
"""

from decimal import Decimal

from django.test import TestCase

from apps.admission.models import Applicant, CETResult
from apps.admission.services.cat_ranking import compute_cat_score, rank_applicants
from apps.institution.models import AcademicInstitution, AcademicYearTerm
from apps.academic.models import College, AcademicProgram


class CATRankingBase(TestCase):
    def setUp(self):
        campus = AcademicInstitution.objects.create(
            campus_code='MAIN', campus_name='Main Campus'
        )
        college = College.objects.create(
            college_code='CS', college_name='College of Sciences', campus=campus
        )
        self.program = AcademicProgram.objects.create(
            program_code='BSCS', program_name='BS Computer Science', college=college
        )
        self.term = AcademicYearTerm.objects.create(
            academic_year='2026-2027', term='1ST', is_active=True
        )

    def make_applicant(self, no, general_average, gwa, status='IN_PROCESS'):
        applicant = Applicant.objects.create(
            application_no=no,
            first_name=f'First{no}',
            last_name=f'Last{no}',
            academic_program=self.program,
            academic_year_term=self.term,
            status=status,
        )
        CETResult.objects.create(
            applicant=applicant,
            general_average=Decimal(general_average),
            gwa=Decimal(gwa),
        )
        return applicant


class TestComputeCatScore(CATRankingBase):
    def test_default_weights(self):
        applicant = self.make_applicant('A-001', '90.00', '1.50')
        # 90 × 0.60 + 1.5 × 0.40 = 54.00 + 0.60 = 54.60
        score = compute_cat_score(applicant.cet_result)
        self.assertEqual(score, Decimal('54.60'))

    def test_custom_weights(self):
        applicant = self.make_applicant('A-002', '80.00', '2.00')
        # 80 × 0.50 + 2 × 0.50 = 41.00
        score = compute_cat_score(
            applicant.cet_result,
            exam_weight=Decimal('0.50'),
            gwa_weight=Decimal('0.50'),
        )
        self.assertEqual(score, Decimal('41.00'))

    def test_score_quantized_to_two_places(self):
        applicant = self.make_applicant('A-003', '85.55', '1.75')
        score = compute_cat_score(applicant.cet_result)
        self.assertEqual(score, score.quantize(Decimal('0.01')))


class TestRankApplicants(CATRankingBase):
    def test_ranking_order_and_persistence(self):
        low = self.make_applicant('A-010', '70.00', '2.50')
        high = self.make_applicant('A-011', '95.00', '1.25')
        mid = self.make_applicant('A-012', '85.00', '1.75')

        ranked = rank_applicants(self.program.pk, self.term.pk)

        self.assertEqual(len(ranked), 3)
        self.assertEqual([r[0].application_no for r in ranked],
                         ['A-011', 'A-012', 'A-010'])
        self.assertEqual([r[2] for r in ranked], [1, 2, 3])

        # Ranks and scores persisted to CETResult
        high.cet_result.refresh_from_db()
        low.cet_result.refresh_from_db()
        self.assertEqual(high.cet_result.rank, 1)
        self.assertEqual(low.cet_result.rank, 3)
        self.assertGreater(high.cet_result.cat_score, low.cet_result.cat_score)

    def test_denied_applicants_excluded(self):
        self.make_applicant('A-020', '90.00', '1.50')
        self.make_applicant('A-021', '99.00', '1.00', status='DENIED')
        ranked = rank_applicants(self.program.pk, self.term.pk)
        self.assertEqual(len(ranked), 1)
        self.assertEqual(ranked[0][0].application_no, 'A-020')

    def test_applicants_without_cet_skipped(self):
        Applicant.objects.create(
            application_no='A-030', first_name='No', last_name='CET',
            academic_program=self.program, academic_year_term=self.term,
        )
        self.make_applicant('A-031', '88.00', '1.50')
        ranked = rank_applicants(self.program.pk, self.term.pk)
        self.assertEqual(len(ranked), 1)

    def test_other_program_not_included(self):
        other_program = AcademicProgram.objects.create(
            program_code='BSIT', program_name='BS Info Tech',
            college=self.program.college,
        )
        self.make_applicant('A-040', '90.00', '1.50')
        other = Applicant.objects.create(
            application_no='A-041', first_name='Other', last_name='Program',
            academic_program=other_program, academic_year_term=self.term,
        )
        CETResult.objects.create(
            applicant=other, general_average=Decimal('95'), gwa=Decimal('1.0')
        )
        ranked = rank_applicants(self.program.pk, self.term.pk)
        self.assertEqual(len(ranked), 1)
        self.assertEqual(ranked[0][0].application_no, 'A-040')
