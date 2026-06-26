"""
Phase 2 — CAT Ranking Formula
From plan.md Section 2.6:

  CAT = (Average_Exam × N%) + (GWA × N%)

  Where:
    Average_Exam = general average from CET raw scores
    GWA = General Weighted Average from secondary school records
    N% = configurable percentage weights
"""

from decimal import Decimal
from typing import List, Tuple

from apps.admission.models import Applicant, CETResult


def compute_cat_score(
    cet_result: CETResult,
    exam_weight: Decimal = Decimal('0.60'),
    gwa_weight: Decimal = Decimal('0.40'),
) -> Decimal:
    """
    Compute CAT score for an applicant.

    Default weights: 60% exam, 40% GWA (configurable per institutional policy).
    """
    average_exam = cet_result.general_average
    gwa = cet_result.gwa

    cat_score = (average_exam * exam_weight) + (gwa * gwa_weight)
    return cat_score.quantize(Decimal('0.01'))


def rank_applicants(
    academic_program_id: int,
    academic_year_term_id: int,
    exam_weight: Decimal = Decimal('0.60'),
    gwa_weight: Decimal = Decimal('0.40'),
) -> List[Tuple[Applicant, Decimal, int]]:
    """
    Rank applicants for a program/term by CAT score.
    Returns list of (applicant, cat_score, rank) tuples.
    """
    applicants = Applicant.objects.filter(
        academic_program_id=academic_program_id,
        academic_year_term_id=academic_year_term_id,
        status__in=['IN_PROCESS', 'ADMITTED'],
    ).select_related('cet_result')

    scored = []
    for applicant in applicants:
        try:
            cet = applicant.cet_result
            score = compute_cat_score(cet, exam_weight, gwa_weight)
            cet.cat_score = score
            cet.save(update_fields=['cat_score'])
            scored.append((applicant, score))
        except CETResult.DoesNotExist:
            continue

    # Sort by score descending
    scored.sort(key=lambda x: x[1], reverse=True)

    # Assign ranks
    ranked = []
    for i, (applicant, score) in enumerate(scored, 1):
        try:
            cet = applicant.cet_result
            cet.rank = i
            cet.save(update_fields=['rank'])
        except CETResult.DoesNotExist:
            pass
        ranked.append((applicant, score, i))

    return ranked
