"""
Project Tubbataha — RBAC Permission Classes
Maps Clerk JWT role claims to Django REST Framework permission classes.

Roles (from plan.md Section 1.4):
  student          — Own enrollment, grades, ledger, COR, clearance
  faculty          — Own sections, grade encoding for own sections
  registrar        — All student records, curriculum, grade corrections
  cashier          — Payment processing, OR generation, cash count, clearance
  accounting_staff — Assessments, ledger, fee templates, chart of accounts
  admin            — Full access except system configuration
  superadmin       — Full access including system config and user management
"""

from rest_framework.permissions import BasePermission


class HasRole(BasePermission):
    """
    Base permission class that checks for a specific role.
    Subclass this and set `allowed_roles` to restrict access.
    """
    allowed_roles = []

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        # In development, Django admin superusers bypass role checks
        if request.user.is_superuser:
            return True
        user_role = getattr(request.user, 'role', None)
        return user_role in self.allowed_roles


class IsStudent(HasRole):
    """Access for students only."""
    allowed_roles = ['student']


class IsFaculty(HasRole):
    """Access for faculty only."""
    allowed_roles = ['faculty']


class IsRegistrar(HasRole):
    """Access for registrar staff."""
    allowed_roles = ['registrar']


class IsCashier(HasRole):
    """Access for cashier staff."""
    allowed_roles = ['cashier']


class IsAccountingStaff(HasRole):
    """Access for accounting staff."""
    allowed_roles = ['accounting_staff']


class IsAdmin(HasRole):
    """Access for admin (full access except system config)."""
    allowed_roles = ['admin', 'superadmin']


class IsSuperAdmin(HasRole):
    """Access for superadmin only (full access including system config)."""
    allowed_roles = ['superadmin']


class IsAdminOrRegistrar(HasRole):
    """Access for admin or registrar staff."""
    allowed_roles = ['admin', 'superadmin', 'registrar']


class IsAdminOrCashier(HasRole):
    """Access for admin or cashier staff."""
    allowed_roles = ['admin', 'superadmin', 'cashier']


class IsAdminOrAccountingStaff(HasRole):
    """Access for admin or accounting staff."""
    allowed_roles = ['admin', 'superadmin', 'accounting_staff']


class IsAdminOrFaculty(HasRole):
    """Access for admin or faculty."""
    allowed_roles = ['admin', 'superadmin', 'faculty']


class IsStaff(HasRole):
    """Access for any staff member (non-student)."""
    allowed_roles = ['faculty', 'registrar', 'cashier', 'accounting_staff', 'admin', 'superadmin']


class IsOwnerOrStaff(BasePermission):
    """
    Object-level permission: allows access if the user is the owner
    of the object (e.g., a student viewing their own record) or staff.
    Requires the view to specify `owner_field` attribute.
    """

    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True
        user_role = getattr(request.user, 'role', None)
        if user_role in ['admin', 'superadmin', 'registrar']:
            return True
        # Check ownership via the field specified on the view
        owner_field = getattr(view, 'owner_field', 'user')
        owner = obj
        for field in owner_field.split('__'):
            owner = getattr(owner, field, None)
        return owner == request.user
