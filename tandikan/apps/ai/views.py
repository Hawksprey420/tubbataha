"""
AI Context Endpoints — Structured JSON for Mynah orchestrator.
5 read-only endpoints providing pre-computed data for agentic consumption.

Endpoints:
  GET /api/v1/ai/enrollment-eligibility/{student_id}/
  GET /api/v1/ai/curriculum-status/{student_id}/
  GET /api/v1/ai/enrollment-period/active/
  GET /api/v1/ai/prerequisites/{subject_id}/
  GET /api/v1/ai/student-balance/{student_id}/
"""

from datetime import date
from decimal import Decimal

from django.db.models import Sum
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def enrollment_eligibility(request, student_id):
    """Check if a student is eligible to enroll. Returns structured reasons."""
    from apps.people.models import Student
    from apps.institution.models import AcademicYearTerm
    from apps.accounting.models import StudentClearance, StudentLedger

    try:
        student = Student.objects.get(student_id=student_id)
    except Student.DoesNotExist:
        return Response({'error': 'Student not found'}, status=status.HTTP_404_NOT_FOUND)

    active_term = AcademicYearTerm.objects.filter(is_active=True).first()
    if not active_term:
        return Response({
            'is_eligible': False,
            'blocking_reasons': ['No active academic term configured.'],
            'warnings': [],
        })

    blocking_reasons = []
    warnings = []

    # Check enrollment period
    try:
        period = active_term.enrollment_period
        today = date.today()
        if today < period.start_date:
            blocking_reasons.append(f'Enrollment period has not started yet (starts {period.start_date}).')
        elif today > period.end_date:
            blocking_reasons.append(f'Enrollment period has ended ({period.end_date}).')
        elif today >= period.late_enrollment_date:
            warnings.append('Late enrollment fee will apply.')
    except Exception:
        blocking_reasons.append('Enrollment period not configured for this term.')

    # Check clearance from previous term
    previous_terms = AcademicYearTerm.objects.filter(
        academic_year__lt=active_term.academic_year
    ).order_by('-academic_year', '-term')
    if previous_terms.exists():
        prev_term = previous_terms.first()
        clearance = StudentClearance.objects.filter(
            student=student, academic_year_term=prev_term
        ).first()
        if clearance and not clearance.is_cleared:
            blocking_reasons.append(f'Not cleared for previous term ({prev_term}).')

    # Check balance
    try:
        config = active_term.registration_config
        if not config.allow_balance_to_register:
            total_balance = StudentLedger.objects.filter(student=student).aggregate(
                total=Sum('balance')
            )['total'] or Decimal('0')
            if total_balance > 0:
                blocking_reasons.append(f'Outstanding balance of ₱{total_balance}.')
    except Exception:
        pass

    return Response({
        'student_id': student.student_id,
        'student_name': f'{student.last_name}, {student.first_name}',
        'term': str(active_term),
        'is_eligible': len(blocking_reasons) == 0,
        'blocking_reasons': blocking_reasons,
        'warnings': warnings,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def curriculum_status(request, student_id):
    """Get a student's curriculum progress."""
    from apps.people.models import Student
    from apps.curriculum.models import CourseOutlineEntry
    from apps.grades.models import GradeEntry

    try:
        student = Student.objects.get(student_id=student_id)
    except Student.DoesNotExist:
        return Response({'error': 'Student not found'}, status=status.HTTP_404_NOT_FOUND)

    if not student.curriculum:
        return Response({'error': 'No curriculum assigned to student.'}, status=status.HTTP_404_NOT_FOUND)

    outline = CourseOutlineEntry.objects.filter(
        curriculum=student.curriculum
    ).select_related('subject').order_by('year_level', 'term')

    # Get completed subjects (grade entries with passing grades)
    completed_entries = GradeEntry.objects.filter(
        student=student,
        grade_point__isnull=False,
        grade_point__remarks__icontains='pass'
    ).values_list('grade_sheet__section__subject__subject_code', flat=True)
    completed_set = set(completed_entries)

    completed = []
    remaining = []
    total_units_completed = Decimal('0')

    for entry in outline:
        subject_data = {
            'subject_code': entry.subject.subject_code,
            'subject_title': entry.subject.subject_title,
            'units': float(entry.subject.academic_units),
            'year_level': entry.year_level,
            'term': entry.term,
        }
        if entry.subject.subject_code in completed_set:
            completed.append(subject_data)
            total_units_completed += entry.subject.academic_units
        else:
            remaining.append(subject_data)

    return Response({
        'student_id': student.student_id,
        'curriculum': student.curriculum.curriculum_code,
        'completed': completed,
        'remaining': remaining,
        'total_units_completed': float(total_units_completed),
        'total_subjects_completed': len(completed),
        'total_subjects_remaining': len(remaining),
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def active_enrollment_period(request):
    """Get the currently active enrollment period."""
    from apps.institution.models import AcademicYearTerm

    active_term = AcademicYearTerm.objects.filter(is_active=True).first()
    if not active_term:
        return Response({'error': 'No active term'}, status=status.HTTP_404_NOT_FOUND)

    today = date.today()
    current_state = 'INACTIVE'

    try:
        ep = active_term.enrollment_period
        if ep.start_date <= today <= ep.end_date:
            current_state = 'ENROLLMENT_OPEN'
            if today >= ep.late_enrollment_date:
                current_state = 'ENROLLMENT_OPEN_LATE'
    except Exception:
        pass

    try:
        adcp = active_term.add_drop_change_period
        if adcp.add_change_start <= today <= adcp.add_change_end:
            current_state = 'ADD_CHANGE_OPEN'
        elif adcp.drop_start <= today <= adcp.drop_end:
            current_state = 'DROP_OPEN'
    except Exception:
        pass

    try:
        gep = active_term.grade_encoding_period
        if gep.encoding_start <= today <= gep.encoding_end:
            current_state = 'GRADE_ENCODING_OPEN'
        elif today > gep.encoding_end:
            current_state = 'CLOSED'
    except Exception:
        pass

    result = {
        'academic_year': active_term.academic_year,
        'term': active_term.term,
        'current_state': current_state,
        'today': str(today),
    }

    try:
        ep = active_term.enrollment_period
        result.update({
            'start_date': str(ep.start_date),
            'end_date': str(ep.end_date),
            'late_enrollment_date': str(ep.late_enrollment_date),
        })
    except Exception:
        pass

    return Response(result)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def prerequisites(request, subject_id):
    """Get prerequisites for a subject."""
    from apps.curriculum.models import Subject, SubjectPrerequisite

    try:
        subject = Subject.objects.get(pk=subject_id)
    except Subject.DoesNotExist:
        return Response({'error': 'Subject not found'}, status=status.HTTP_404_NOT_FOUND)

    prereqs = SubjectPrerequisite.objects.filter(
        subject=subject
    ).select_related('prerequisite')

    return Response({
        'subject_code': subject.subject_code,
        'subject_title': subject.subject_title,
        'prerequisites': [
            {
                'subject_code': p.prerequisite.subject_code,
                'subject_title': p.prerequisite.subject_title,
                'units': float(p.prerequisite.academic_units),
            }
            for p in prereqs
        ],
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def student_balance(request, student_id):
    """Get a student's current financial balance."""
    from apps.people.models import Student
    from apps.accounting.models import Assessment, StudentLedger
    from apps.cashier.models import Payment
    from apps.institution.models import AcademicYearTerm

    try:
        student = Student.objects.get(student_id=student_id)
    except Student.DoesNotExist:
        return Response({'error': 'Student not found'}, status=status.HTTP_404_NOT_FOUND)

    active_term = AcademicYearTerm.objects.filter(is_active=True).first()
    assessment = None
    if active_term:
        assessment = Assessment.objects.filter(
            student=student, academic_year_term=active_term
        ).first()

    total_assessed = assessment.total_amount if assessment else Decimal('0')
    total_paid = Payment.objects.filter(
        student=student
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    return Response({
        'student_id': student.student_id,
        'total_assessed': float(total_assessed),
        'total_paid': float(total_paid),
        'balance': float(total_assessed - total_paid),
        'term': str(active_term) if active_term else None,
    })
