"""
Project Tubbataha — Clerk JWT Authentication
Pre-wired authentication backend for Clerk JWT tokens.

In development, this gracefully falls through to session authentication.
In production, Clerk JWT is the primary authentication mechanism.

To activate:
1. Set CLERK_JWKS_URL in your .env to your Clerk instance's JWKS endpoint
2. Set CLERK_SECRET_KEY in your .env

The JWT payload from Clerk includes:
{
    "sub": "user_xxx",
    "role": "student" | "faculty" | "registrar" | "cashier" | "accounting_staff" | "admin" | "superadmin",
    ...
}
"""

import logging

from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

logger = logging.getLogger(__name__)

User = get_user_model()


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
        Decode and verify Clerk JWT token.

        TODO: When Clerk is configured, implement JWKS-based verification:
        1. Fetch JWKS from settings.CLERK_JWKS_URL
        2. Verify token signature using the matching key
        3. Validate claims (iss, exp, aud)
        """
        import jwt

        # TODO: Replace with JWKS verification when Clerk is configured
        # For now, decode without verification (development only)
        try:
            payload = jwt.decode(
                token,
                options={"verify_signature": False},
                algorithms=["RS256"],
            )
            return payload
        except jwt.PyJWTError as e:
            raise AuthenticationFailed(f'JWT decode error: {e}')

    def _get_or_create_user(self, payload):
        """
        Get or create a Django user from Clerk JWT claims.
        Maps Clerk user ID and role to Django user model.
        """
        clerk_user_id = payload.get('sub', '')
        role = payload.get('role', 'student')
        email = payload.get('email', '')
        first_name = payload.get('first_name', '')
        last_name = payload.get('last_name', '')

        user, created = User.objects.get_or_create(
            username=clerk_user_id,
            defaults={
                'email': email,
                'first_name': first_name,
                'last_name': last_name,
                'role': role,
            }
        )

        if not created and user.role != role:
            user.role = role
            user.save(update_fields=['role'])

        return user

    def authenticate_header(self, request):
        return 'Bearer realm="tandikan"'
