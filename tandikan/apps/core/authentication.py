"""
Project Tubbataha — Clerk JWT Authentication
Authentication backend for Clerk JWT tokens, verified via JWKS.

In development, this gracefully falls through to session authentication
when Clerk keys are still placeholders. Once CLERK_JWKS_URL/CLERK_ISSUER/
CLERK_SECRET_KEY point at a real Clerk instance, Clerk JWT becomes the
primary authentication mechanism.

The JWT payload from Clerk includes:
{
    "sub": "user_xxx",
    "role": "student" | "faculty" | "department_chair" | "registrar" | "cashier"
          | "accounting" | "college_admin" | "campus_admin" | "university_admin"
          | "system_admin",
    "student_id": "2024-00001",   # custom claim, set via a Clerk JWT template — only present for students
    "employee_id": "EMP-00001",  # custom claim — only present for non-student (staff) roles
    ...
}
"""

import logging

import jwt
from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

logger = logging.getLogger(__name__)

User = get_user_model()

# Cached across requests — PyJWKClient handles its own key-set caching and
# refetches on an unrecognized `kid`, so a single module-level client is safe
# to reuse for the life of the process.
_jwks_client = None


def _get_jwks_client():
    global _jwks_client
    if _jwks_client is None or _jwks_client.uri != settings.CLERK_JWKS_URL:
        _jwks_client = jwt.PyJWKClient(settings.CLERK_JWKS_URL)
    return _jwks_client


class ClerkJWTAuthentication(BaseAuthentication):
    """
    Authenticates users via Clerk JWT tokens.

    Expected header: Authorization: Bearer <jwt_token>

    In development mode (when Clerk keys are placeholders), this
    authentication class gracefully returns None, allowing the
    next authentication class (SessionAuthentication) to handle the request.
    """

    def authenticate(self, request):
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')

        if not auth_header.startswith('Bearer '):
            return None

        token = auth_header.split(' ', 1)[1]

        # Check if Clerk is configured (not placeholder values)
        if 'placeholder' in settings.CLERK_SECRET_KEY:
            logger.debug('Clerk JWT auth skipped — using placeholder credentials')
            return None

        try:
            payload = self._decode_token(token)
        except Exception as e:
            raise AuthenticationFailed(f'Invalid Clerk JWT token: {e}')

        user = self._get_or_create_user(payload)
        return (user, payload)

    def _decode_token(self, token):
        """
        Decode and verify a Clerk JWT via JWKS: fetches the signing key
        matching the token's `kid`, verifies the RS256 signature, and
        validates `iss`/`exp`/`iat` (all required, per Clerk's token format).
        """
        try:
            signing_key = _get_jwks_client().get_signing_key_from_jwt(token)
            payload = jwt.decode(
                token,
                signing_key.key,
                algorithms=['RS256'],
                issuer=settings.CLERK_ISSUER,
                options={'require': ['exp', 'iat', 'sub']},
            )
            return payload
        except jwt.PyJWTError as e:
            raise AuthenticationFailed(f'JWT verification failed: {e}')

    def _get_or_create_user(self, payload):
        """
        Get or create a Django user from Clerk JWT claims, and — for
        student-role tokens — link the identity to the matching
        `people.Student` row so student-scoped endpoints resolve correctly.

        `role` is NOT persisted as a model field: the stock `auth.User`
        model has no such column (no custom user model exists in this
        project), so it's set as a plain runtime attribute instead. This is
        sufficient for apps.core.permissions.HasRole, which only ever reads
        it via getattr(request.user, 'role', None).
        """
        clerk_user_id = payload.get('sub', '')
        role = payload.get('role', 'student')
        email = payload.get('email', '')
        first_name = payload.get('first_name', '')
        last_name = payload.get('last_name', '')

        user, _ = User.objects.get_or_create(
            username=clerk_user_id,
            defaults={
                'email': email,
                'first_name': first_name,
                'last_name': last_name,
            },
        )
        user.role = role

        if role == 'student':
            self._link_student(user, payload)
        else:
            self._link_employee(user, payload)

        return user

    def _link_student(self, user, payload):
        """
        Resolve and persist the people.Student <-> auth.User link for a
        student-role token, if not already linked. Prefers the `student_id`
        custom claim (set up via a Clerk JWT template); falls back to an
        email match. Logs rather than raises if neither resolves, since a
        newly-admitted student may not have a Tandikan record yet.
        """
        from apps.people.models import Student

        if Student.objects.filter(user=user).exists():
            return

        student_id = payload.get('student_id')
        student = None
        if student_id:
            student = Student.objects.filter(student_id=student_id).first()
        if student is None and user.email:
            student = Student.objects.filter(email=user.email).first()

        if student is not None:
            student.user = user
            student.clerk_user_id = payload.get('sub', '')
            student.save(update_fields=['user', 'clerk_user_id'])
        else:
            logger.warning(
                'Clerk user %s has role=student but no matching people.Student '
                '(student_id claim=%r, email=%r)',
                user.username, student_id, user.email,
            )

    def _link_employee(self, user, payload):
        """
        Resolve and persist the people.Employee <-> auth.User link for any
        non-student (staff/faculty/admin-tier) role token, mirroring
        _link_student's pattern. Prefers the `employee_id` custom claim;
        falls back to an email match. Logs rather than raises if neither
        resolves, since a newly-provisioned staff account may not have a
        Tandikan record yet.
        """
        from apps.people.models import Employee

        if Employee.objects.filter(user=user).exists():
            return

        employee_id = payload.get('employee_id')
        employee = None
        if employee_id:
            employee = Employee.objects.filter(employee_id=employee_id).first()
        if employee is None and user.email:
            employee = Employee.objects.filter(email=user.email).first()

        if employee is not None:
            employee.user = user
            employee.save(update_fields=['user'])
        else:
            logger.warning(
                'Clerk user %s has role=%s but no matching people.Employee '
                '(employee_id claim=%r, email=%r)',
                user.username, payload.get('role', 'student'), employee_id, user.email,
            )

    def authenticate_header(self, request):
        return 'Bearer realm="tandikan"'
