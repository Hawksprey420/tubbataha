"""
Project Tubbataha — Tandikan Production Settings
Uses PostgreSQL via Supabase. All secrets from environment variables.
"""

import dj_database_url
from .base import *  # noqa: F401, F403

# =============================================================================
# PRODUCTION OVERRIDES
# =============================================================================

DEBUG = False

SECRET_KEY = os.environ['SECRET_KEY']

ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '').split(',')

# =============================================================================
# DATABASE — PostgreSQL via Supabase
# =============================================================================

DATABASES = {
    'default': dj_database_url.parse(
        os.environ['DATABASE_URL'],
        conn_max_age=600,
        ssl_require=True,
    )
}

# =============================================================================
# SECURITY
# =============================================================================

SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
X_FRAME_OPTIONS = 'DENY'
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# =============================================================================
# CORS — Restricted to Mynah frontend
# =============================================================================

CORS_ALLOW_ALL_ORIGINS = False
