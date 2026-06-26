"""
Phase 2 — Academic Calendar State Machine
Implements the state machine from plan.md Section 2.4.

States:
  INACTIVE           → No operations permitted
  ENROLLMENT_OPEN    → Enrollment proper permitted
  ENROLLMENT_LATE    → Late enrollment (fee applies)
  ADD_CHANGE_OPEN    → Add/Change of subjects permitted
  DROP_OPEN          → Subject dropping permitted
  GRADE_ENCODING_OPEN → Faculty grade encoding permitted
  CLOSED             → Read-only; corrections need registrar override
"""

from datetime import date
from enum import Enum
from typing import Optional


class CalendarState(Enum):
    INACTIVE = 'INACTIVE'
    ENROLLMENT_OPEN = 'ENROLLMENT_OPEN'
    ENROLLMENT_LATE = 'ENROLLMENT_LATE'
    ADD_CHANGE_OPEN = 'ADD_CHANGE_OPEN'
    DROP_OPEN = 'DROP_OPEN'
    GRADE_ENCODING_OPEN = 'GRADE_ENCODING_OPEN'
    CLOSED = 'CLOSED'


def get_calendar_state(academic_year_term, reference_date: Optional[date] = None) -> CalendarState:
    """
    Compute the current academic calendar state for a given term.
    Uses reference_date for testability (defaults to today).
    """
    today = reference_date or date.today()

    # Check enrollment period
    try:
        ep = academic_year_term.enrollment_period
        if ep.start_date <= today <= ep.end_date:
            if today >= ep.late_enrollment_date:
                return CalendarState.ENROLLMENT_LATE
            return CalendarState.ENROLLMENT_OPEN
    except Exception:
        pass

    # Check add/drop/change period
    try:
        adcp = academic_year_term.add_drop_change_period
        if adcp.add_change_start <= today <= adcp.add_change_end:
            return CalendarState.ADD_CHANGE_OPEN
        if adcp.drop_start <= today <= adcp.drop_end:
            return CalendarState.DROP_OPEN
    except Exception:
        pass

    # Check grade encoding period
    try:
        gep = academic_year_term.grade_encoding_period
        if gep.encoding_start <= today <= gep.encoding_end:
            return CalendarState.GRADE_ENCODING_OPEN
        if today > gep.encoding_end:
            return CalendarState.CLOSED
    except Exception:
        pass

    return CalendarState.INACTIVE


def is_operation_permitted(academic_year_term, operation: str, reference_date: Optional[date] = None) -> tuple:
    """
    Check if a specific operation is permitted in the current calendar state.

    Operations:
      'enroll'        — Requires ENROLLMENT_OPEN or ENROLLMENT_LATE
      'add_change'    — Requires ADD_CHANGE_OPEN
      'drop'          — Requires DROP_OPEN
      'grade_encode'  — Requires GRADE_ENCODING_OPEN
      'grade_correct' — Requires registrar override in CLOSED state

    Returns (is_permitted: bool, reason: str)
    """
    state = get_calendar_state(academic_year_term, reference_date)

    OPERATION_STATES = {
        'enroll': [CalendarState.ENROLLMENT_OPEN, CalendarState.ENROLLMENT_LATE],
        'add_change': [CalendarState.ADD_CHANGE_OPEN],
        'drop': [CalendarState.DROP_OPEN],
        'grade_encode': [CalendarState.GRADE_ENCODING_OPEN],
        'grade_correct': [CalendarState.CLOSED, CalendarState.GRADE_ENCODING_OPEN],
    }

    permitted_states = OPERATION_STATES.get(operation, [])

    if state in permitted_states:
        return True, f'Operation "{operation}" permitted in state {state.value}.'
    else:
        return False, (
            f'Operation "{operation}" not permitted. '
            f'Current state: {state.value}. '
            f'Required: {", ".join(s.value for s in permitted_states)}.'
        )
