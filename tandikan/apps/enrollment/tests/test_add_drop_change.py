"""
Tests for Add/Drop/Change logic (plan.md Section 2.5).
State gating uses the real clock inside the service, so periods are
built relative to today: no enrollment period covers today.
"""

from datetime import time, timedelta
from decimal import Decimal

from django.test import TestCase

from apps.enrollment.services.add_drop_change import add_subject, drop_subject, change_subject
from apps.enrollment.models import EnrollmentRecord, StudentLoad, AddDropChangeLog

from .fixtures import (
    TODAY, make_term, make_adc_period, make_program,
    make_student, make_subject, make_section,
)


class AddDropChangeBase(TestCase):
    def setUp(self):
        self.term = make_term()
        self.program = make_program()
        self.student = make_student(self.program)
        self.enrollment = EnrollmentRecord.objects.create(
            student=self.student, academic_year_term=self.term
        )
        self.subject = make_subject('CS101')
        self.section = make_section(self.subject, self.term)

    def open_add_change(self):
        return make_adc_period(
            self.term,
            add_change_start=TODAY - timedelta(days=1),
            add_change_end=TODAY + timedelta(days=5),
            drop_start=TODAY + timedelta(days=6),
            drop_end=TODAY + timedelta(days=10),
        )

    def open_drop(self):
        return make_adc_period(
            self.term,
            add_change_start=TODAY - timedelta(days=10),
            add_change_end=TODAY - timedelta(days=5),
            drop_start=TODAY - timedelta(days=1),
            drop_end=TODAY + timedelta(days=5),
        )


class TestAdd(AddDropChangeBase):
    def test_add_outside_window_denied(self):
        # No ADC period at all → INACTIVE
        ok, reason = add_subject(self.student, self.term, self.section.pk)
        self.assertFalse(ok)
        self.assertIn('not permitted', reason)

    def test_add_success(self):
        self.open_add_change()
        ok, msg = add_subject(self.student, self.term, self.section.pk)
        self.assertTrue(ok, msg)
        self.assertTrue(StudentLoad.objects.filter(
            enrollment=self.enrollment, section=self.section, status='ACTIVE'
        ).exists())
        self.section.refresh_from_db()
        self.assertEqual(self.section.current_enrollment_count, 1)
        log = AddDropChangeLog.objects.get(student=self.student)
        self.assertEqual(log.transaction_type, 'ADD')
        self.assertEqual(log.section_to, self.section)

    def test_add_full_section_denied(self):
        self.open_add_change()
        self.section.current_enrollment_count = self.subject.max_class_size
        self.section.save()
        ok, reason = add_subject(self.student, self.term, self.section.pk)
        self.assertFalse(ok)
        self.assertIn('Class full', reason)

    def test_add_conflicting_schedule_denied(self):
        self.open_add_change()
        # Existing active load MWF 8:00-9:00
        StudentLoad.objects.create(
            enrollment=self.enrollment, section=self.section, status='ACTIVE'
        )
        other = make_section(
            make_subject('CS105'), self.term, code='CS105-A',
            schedule_day='MWF',
            schedule_time_start=time(8, 30), schedule_time_end=time(9, 30),
        )
        ok, reason = add_subject(self.student, self.term, other.pk)
        self.assertFalse(ok)
        self.assertIn('conflict', reason.lower())


class TestDrop(AddDropChangeBase):
    def test_drop_outside_window_denied(self):
        self.open_add_change()  # drop window not yet open
        StudentLoad.objects.create(
            enrollment=self.enrollment, section=self.section, status='ACTIVE'
        )
        ok, reason = drop_subject(self.student, self.term, self.section.pk)
        self.assertFalse(ok)

    def test_drop_success(self):
        self.open_drop()
        StudentLoad.objects.create(
            enrollment=self.enrollment, section=self.section, status='ACTIVE'
        )
        self.section.current_enrollment_count = 1
        self.section.save()

        ok, msg = drop_subject(self.student, self.term, self.section.pk)
        self.assertTrue(ok, msg)
        load = StudentLoad.objects.get(enrollment=self.enrollment, section=self.section)
        self.assertEqual(load.status, 'DROPPED')
        self.section.refresh_from_db()
        self.assertEqual(self.section.current_enrollment_count, 0)
        log = AddDropChangeLog.objects.get(student=self.student)
        self.assertEqual(log.transaction_type, 'DROP')
        self.assertEqual(log.section_from, self.section)


class TestChange(AddDropChangeBase):
    def test_change_success(self):
        self.open_add_change()
        StudentLoad.objects.create(
            enrollment=self.enrollment, section=self.section, status='ACTIVE'
        )
        self.section.current_enrollment_count = 1
        self.section.save()

        target = make_section(
            self.subject, self.term, code='CS101-B',
            schedule_day='TTh',
            schedule_time_start=time(10, 0), schedule_time_end=time(11, 0),
        )

        ok, msg = change_subject(self.student, self.term, self.section.pk, target.pk)
        self.assertTrue(ok, msg)

        old_load = StudentLoad.objects.get(enrollment=self.enrollment, section=self.section)
        self.assertEqual(old_load.status, 'CHANGED')
        self.assertTrue(StudentLoad.objects.filter(
            enrollment=self.enrollment, section=target, status='ACTIVE'
        ).exists())

        self.section.refresh_from_db()
        target.refresh_from_db()
        self.assertEqual(self.section.current_enrollment_count, 0)
        self.assertEqual(target.current_enrollment_count, 1)

        log = AddDropChangeLog.objects.get(student=self.student)
        self.assertEqual(log.transaction_type, 'CHANGE')
        self.assertEqual(log.section_from, self.section)
        self.assertEqual(log.section_to, target)

    def test_change_to_full_section_denied(self):
        self.open_add_change()
        StudentLoad.objects.create(
            enrollment=self.enrollment, section=self.section, status='ACTIVE'
        )
        target = make_section(
            self.subject, self.term, code='CS101-B',
            current_enrollment_count=self.subject.max_class_size,
        )
        ok, reason = change_subject(self.student, self.term, self.section.pk, target.pk)
        self.assertFalse(ok)
        self.assertIn('Class full', reason)
