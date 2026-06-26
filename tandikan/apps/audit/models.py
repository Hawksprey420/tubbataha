"""
Layer 10 — Audit Log
Captures all sensitive mutations across the system.

Audited actions (from plan.md):
  GRADE_CORRECTION
  STUDENT_INFO_CORRECTION
  PAYMENT_POSTED
  ASSESSMENT_FINALIZED
  ENROLLMENT_RECORD_MODIFIED
  CLEARANCE_GRANTED
"""

from django.conf import settings
from django.db import models
from django.utils import timezone


class AuditLog(models.Model):
    ACTION_CHOICES = [
        ('GRADE_CORRECTION', 'Grade Correction'),
        ('STUDENT_INFO_CORRECTION', 'Student Info Correction'),
        ('PAYMENT_POSTED', 'Payment Posted'),
        ('ASSESSMENT_FINALIZED', 'Assessment Finalized'),
        ('ENROLLMENT_RECORD_MODIFIED', 'Enrollment Record Modified'),
        ('CLEARANCE_GRANTED', 'Clearance Granted'),
        ('CREATE', 'Create'),
        ('UPDATE', 'Update'),
        ('DELETE', 'Delete'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='audit_logs'
    )
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    model_name = models.CharField(max_length=100)
    object_id = models.CharField(max_length=100)
    old_value_json = models.JSONField(null=True, blank=True)
    new_value_json = models.JSONField(null=True, blank=True)
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Audit Log'
        verbose_name_plural = 'Audit Logs'

    def __str__(self):
        return f"[{self.timestamp:%Y-%m-%d %H:%M}] {self.user} — {self.action} {self.model_name}#{self.object_id}"
