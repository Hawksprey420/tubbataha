"""
Project Tubbataha — Tandikan Development Settings
Uses SQLite for local development. Switch to PostgreSQL by setting DATABASE_URL.
"""

from .base import *  # noqa: F401, F403

# =============================================================================
# DEVELOPMENT OVERRIDES
# =============================================================================

DEBUG = True

SECRET_KEY = os.environ.get(
    'SECRET_KEY',
    'django-insecure-tubbataha-dev-key-change-in-production'
)

ALLOWED_HOSTS = ['localhost', '127.0.0.1', '0.0.0.0']

# =============================================================================
# DATABASE — SQLite for local dev, PostgreSQL via DATABASE_URL if set
# =============================================================================

import dj_database_url

DATABASE_URL = os.environ.get('DATABASE_URL')

if DATABASE_URL:
    DATABASES = {
        'default': dj_database_url.parse(DATABASE_URL, conn_max_age=600)
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

# =============================================================================
# DEVELOPMENT AUTHENTICATION
# In development, use session auth (Django admin login) as primary.
# Clerk JWT auth is still available but falls through to session auth.
# =============================================================================

REST_FRAMEWORK['DEFAULT_AUTHENTICATION_CLASSES'] = [
    'rest_framework.authentication.SessionAuthentication',
    'apps.core.authentication.ClerkJWTAuthentication',
]

# =============================================================================
# CORS — Allow all in development
# =============================================================================

CORS_ALLOW_ALL_ORIGINS = True
