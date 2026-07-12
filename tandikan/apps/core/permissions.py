"""
Project Tubbataha — RBAC Permission Classes
Maps Clerk JWT role claims to Django REST Framework permission classes.

Roles (from prisms_plan.md Module 01 — Identity & Access Management):
  student           — Own enrollment, grades, ledger, COR, clearance
  faculty           — Own sections, grade encoding for own sections
  department_chair  — Faculty scoped to their own College (chair authority)
  registrar         — All student records, curriculum, grade corrections
  cashier           — Payment processing, OR generation, cash count, clearance
  accounting        — Assessments, ledger, fee templates, chart of accounts
  college_admin     — Full access scoped to one academic.College
  campus_admin      — Full access scoped to one institution.AcademicInstitution
  university_admin  — Full access except system configuration (global scope)
  system_admin      — Full access including system config and user management
"""

from rest_framework.permissions import BasePermission

ADMIN_ROLES = ['college_admin', 'campus_admin', 'university_admin', 'system_admin']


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


class IsDepartmentChair(HasRole):
    """Access for department chairs only."""
    allowed_roles = ['department_chair']


class IsRegistrar(HasRole):
    """Access for registrar staff."""
    allowed_roles = ['registrar']


class IsCashier(HasRole):
    """Access for cashier staff."""
    allowed_roles = ['cashier']


class IsAccountingStaff(HasRole):
    """Access for accounting staff."""
    allowed_roles = ['accounting']


class IsCollegeAdmin(HasRole):
    """Access for college administrators (scoped to one College)."""
    allowed_roles = ['college_admin']


class IsCampusAdmin(HasRole):
    """Access for campus administrators (scoped to one AcademicInstitution)."""
    allowed_roles = ['campus_admin']


class IsUniversityAdmin(HasRole):
    """Access for university administrators (full access except system config)."""
    allowed_roles = ['university_admin']


class IsSystemAdmin(HasRole):
    """Access for system administrators only (full access including system config)."""
    allowed_roles = ['system_admin']


class IsAnyAdmin(HasRole):
    """Access for any of the four admin tiers."""
    allowed_roles = ADMIN_ROLES


class IsAdminOrRegistrar(HasRole):
    """Access for any admin tier or registrar staff."""
    allowed_roles = ADMIN_ROLES + ['registrar']


class IsAdminOrCashier(HasRole):
    """Access for any admin tier or cashier staff."""
    allowed_roles = ADMIN_ROLES + ['cashier']


class IsAdminOrAccountingStaff(HasRole):
    """Access for any admin tier or accounting staff."""
    allowed_roles = ADMIN_ROLES + ['accounting']


class IsAdminOrFaculty(HasRole):
    """Access for any admin tier or faculty."""
    allowed_roles = ADMIN_ROLES + ['faculty']


class IsStaff(HasRole):
    """Access for any staff member (non-student)."""
    allowed_roles = ['faculty', 'department_chair', 'registrar', 'cashier', 'accounting'] + ADMIN_ROLES


class ScopedAdminPermission(BasePermission):
    """
    Object-level permission for college_admin/campus_admin: restricts access
    to objects within the admin's own assigned scope (people.Employee's
    `assigned_college`/`assigned_campus`). Not yet wired to any view — this
    is infrastructure for a follow-up phase that assigns specific endpoints
    to these two scoped roles.

    Subclass and set `scope_field` (the FK path on the object to compare
    against, e.g. 'academic_program__college') to use.
    """
    scope_field = None

    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True
        user_role = getattr(request.user, 'role', None)
        if user_role in ('university_admin', 'system_admin'):
            return True
        employee = getattr(request.user, 'employee_profile', None)
        if employee is None or self.scope_field is None:
            return False
        obj_scope = obj
        for field in self.scope_field.split('__'):
            obj_scope = getattr(obj_scope, field, None)
        if user_role == 'college_admin':
            return obj_scope == employee.assigned_college
        if user_role == 'campus_admin':
            return obj_scope == employee.assigned_campus
        return False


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
        if user_role in ['university_admin', 'system_admin', 'registrar']:
            return True
        # Check ownership via the field specified on the view
        owner_field = getattr(view, 'owner_field', 'user')
        owner = obj
        for field in owner_field.split('__'):
            owner = getattr(owner, field, None)
        return owner == request.user
