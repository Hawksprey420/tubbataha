"""
Audit signals — automatically logs sensitive model changes.
"""

import json
import logging

from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from .models import AuditLog
from .middleware import get_current_user, get_current_ip

logger = logging.getLogger(__name__)

# Models that should be audited on every save/delete
AUDITED_MODELS = [
    'apps.enrollment.EnrollmentRecord',
    'apps.enrollment.StudentLoad',
    'apps.enrollment.AddDropChangeLog',
    'apps.accounting.Assessment',
    'apps.accounting.StudentClearance',
    'apps.grades.GradeEntry',
    'apps.grades.GradeCorrection',
    'apps.cashier.Payment',
    'apps.people.Student',
]


def create_audit_entry(action, instance, old_values=None, new_values=None):
    """Helper to create an audit log entry."""
    try:
        user = get_current_user()
        if user and not user.is_authenticated:
            user = None

        AuditLog.objects.create(
            user=user,
            action=action,
            model_name=f"{instance._meta.app_label}.{instance.__class__.__name__}",
            object_id=str(instance.pk),
            old_value_json=old_values,
            new_value_json=new_values,
            ip_address=get_current_ip(),
        )
    except Exception as e:
        logger.error(f"Failed to create audit log: {e}")


def should_audit(instance):
    """Check if the given model instance should be audited."""
    model_path = f"{instance._meta.app_label}.{instance.__class__.__name__}"
    return model_path in AUDITED_MODELS


@receiver(post_save)
def audit_post_save(sender, instance, created, **kwargs):
    """Audit log on model save."""
    if sender == AuditLog:
        return
    if not should_audit(instance):
        return

    action = 'CREATE' if created else 'UPDATE'
    try:
        new_values = {
            field.name: str(getattr(instance, field.name, ''))
            for field in instance._meta.fields
        }
    except Exception:
        new_values = {}

    create_audit_entry(action, instance, new_values=new_values)


@receiver(post_delete)
def audit_post_delete(sender, instance, **kwargs):
    """Audit log on model delete."""
    if sender == AuditLog:
        return
    if not should_audit(instance):
        return

    try:
        old_values = {
            field.name: str(getattr(instance, field.name, ''))
            for field in instance._meta.fields
        }
    except Exception:
        old_values = {}

    create_audit_entry('DELETE', instance, old_values=old_values)
