"""
=============================================================================
config/settings/development.py
=============================================================================
Development settings — used when running locally with docker-compose.

HOW TO ACTIVATE:
    This is activated automatically by manage.py if you add this to manage.py:

        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')

    Or set it explicitly in your local .env:
        DJANGO_SETTINGS_MODULE=config.settings.development

WHAT THIS FILE DOES:
    - Imports everything from base.py
    - Overrides DEBUG, ALLOWED_HOSTS, CORS, CSRF to be permissive for local dev
    - Keeps security settings relaxed (no HTTPS enforcement)
    - Enables verbose logging
=============================================================================
"""

from .base import *

# =============================================================================
# Core
# =============================================================================
DEBUG = True

ALLOWED_HOSTS = [
    "127.0.0.1",
    "localhost",
    "testserver",
]

# =============================================================================
# CORS — permissive for local development
# Frontend runs on localhost:5173, backend on localhost:8000
# =============================================================================
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://localhost:5173",
    "https://127.0.0.1:5173",
]
CORS_ALLOW_CREDENTIALS = True

# =============================================================================
# CSRF
# =============================================================================
CSRF_TRUSTED_ORIGINS = [
    "https://localhost:5173",
    "https://localhost:8000",
]

# =============================================================================
# Cookies — HTTPS is only used even on dev
# =============================================================================
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 0

# =============================================================================
# Testing — disable SSL redirect and frame deny for testing purposes
# =============================================================================
TESTING = 'test' in sys.argv or 'pytest' in sys.modules
if TESTING:
    SECURE_SSL_REDIRECT = False
    SECURE_FRAME_DENY = False
    REST_FRAMEWORK = {
        **REST_FRAMEWORK, 
        'DEFAULT_THROTTLE_CLASSES': [],
        'DEFAULT_THROTTLE_RATES': {},
    }
else:
    SECURE_SSL_REDIRECT = True

DISABLE_THROTTLING = False

# =============================================================================
# Logging — verbose in dev so you can see everything
# =============================================================================
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'level': 'DEBUG',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'DEBUG',
    },
    'loggers': {
        'users.serializers': {
            'handlers': ['console'],
            'level': 'DEBUG',
            'propagate': True,
        },
        '': {
            'handlers': ['console'],
            'level': 'DEBUG',
        },
    },
}