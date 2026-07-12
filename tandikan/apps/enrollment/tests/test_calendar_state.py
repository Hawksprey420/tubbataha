"""
Tests for the academic calendar state machine (plan.md Section 2.4).
Uses reference_date injection — no dependency on the real clock.
"""

from datetime import date

from django.test import TestCase

from apps.enrollment.services.calendar_state import (
    CalendarState, get_calendar_state, is_operation_permitted,
)

from .fixtures import (
    make_term, make_enrollment_period, make_adc_period, make_grade_encoding_period,
)


class CalendarStateTests(TestCase):
    """Fixed timeline for one term:
    enrollment  Jun 1 – Jun 20 (late from Jun 15)
    add/change  Jun 21 – Jun 30
    drop        Jul 1 – Jul 10
    encoding    Oct 1 – Oct 15
    """

    def setUp(self):
        self.term = make_term()
        make_enrollment_period(
            self.term,
            start_date=date(2026, 6, 1),
            end_date=date(2026, 6, 20),
            late_enrollment_date=date(2026, 6, 15),
        )
        make_adc_period(
            self.term,
            add_change_start=date(2026, 6, 21),
            add_change_end=date(2026, 6, 30),
            drop_start=date(2026, 7, 1),
            drop_end=date(2026, 7, 10),
        )
        make_grade_encoding_period(
            self.term,
            encoding_start=date(2026, 10, 1),
            encoding_end=date(2026, 10, 15),
        )

    def state_on(self, d):
        return get_calendar_state(self.term, reference_date=d)

    def test_before_everything_is_inactive(self):
        self.assertEqual(self.state_on(date(2026, 5, 1)), CalendarState.INACTIVE)

    def test_enrollment_open(self):
        self.assertEqual(self.state_on(date(2026, 6, 5)), CalendarState.ENROLLMENT_OPEN)

    def test_enrollment_late(self):
        self.assertEqual(self.state_on(date(2026, 6, 16)), CalendarState.ENROLLMENT_LATE)

    def test_add_change_open(self):
        self.assertEqual(self.state_on(date(2026, 6, 25)), CalendarState.ADD_CHANGE_OPEN)

    def test_drop_open(self):
        self.assertEqual(self.state_on(date(2026, 7, 5)), CalendarState.DROP_OPEN)

    def test_grade_encoding_open(self):
        self.assertEqual(self.state_on(date(2026, 10, 10)), CalendarState.GRADE_ENCODING_OPEN)

    def test_closed_after_encoding(self):
        self.assertEqual(self.state_on(date(2026, 10, 20)), CalendarState.CLOSED)

    def test_gap_between_periods_is_inactive(self):
        # Between drop end (Jul 10) and encoding start (Oct 1)
        self.assertEqual(self.state_on(date(2026, 8, 15)), CalendarState.INACTIVE)


class OperationGatingTests(TestCase):
    def setUp(self):
        self.term = make_term()
        make_enrollment_period(
            self.term,
            start_date=date(2026, 6, 1),
            end_date=date(2026, 6, 20),
            late_enrollment_date=date(2026, 6, 15),
        )
        make_adc_period(
            self.term,
            add_change_start=date(2026, 6, 21),
            add_change_end=date(2026, 6, 30),
            drop_start=date(2026, 7, 1),
            drop_end=date(2026, 7, 10),
        )
        make_grade_encoding_period(
            self.term,
            encoding_start=date(2026, 10, 1),
            encoding_end=date(2026, 10, 15),
        )

    def test_enroll_permitted_during_enrollment(self):
        ok, _ = is_operation_permitted(self.term, 'enroll', date(2026, 6, 5))
        self.assertTrue(ok)

    def test_enroll_permitted_during_late_enrollment(self):
        ok, _ = is_operation_permitted(self.term, 'enroll', date(2026, 6, 18))
        self.assertTrue(ok)

    def test_enroll_denied_during_add_change(self):
        ok, reason = is_operation_permitted(self.term, 'enroll', date(2026, 6, 25))
        self.assertFalse(ok)
        self.assertIn('ADD_CHANGE_OPEN', reason)

    def test_add_change_gated(self):
        self.assertTrue(is_operation_permitted(self.term, 'add_change', date(2026, 6, 25))[0])
        self.assertFalse(is_operation_permitted(self.term, 'add_change', date(2026, 7, 5))[0])

    def test_drop_gated(self):
        self.assertTrue(is_operation_permitted(self.term, 'drop', date(2026, 7, 5))[0])
        self.assertFalse(is_operation_permitted(self.term, 'drop', date(2026, 6, 25))[0])

    def test_grade_encode_gated(self):
        self.assertTrue(is_operation_permitted(self.term, 'grade_encode', date(2026, 10, 10))[0])
        self.assertFalse(is_operation_permitted(self.term, 'grade_encode', date(2026, 7, 5))[0])

    def test_grade_correct_permitted_when_closed(self):
        self.assertTrue(is_operation_permitted(self.term, 'grade_correct', date(2026, 10, 20))[0])

    def test_unknown_operation_denied(self):
        self.assertFalse(is_operation_permitted(self.term, 'time_travel', date(2026, 6, 5))[0])
