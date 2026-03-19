"""
=============================================================================
config/settings/base.py
=============================================================================
Base settings shared by ALL environments (development and production).
Never use this file directly — use development.py or production.py instead.

HOW THE SPLIT WORKS:
    config/settings/
        base.py         ← this file — shared settings
        development.py  ← imports base, overrides for local dev
        production.py   ← imports base, overrides for Azure deployment

HOW DJANGO KNOWS WHICH TO USE:
    The DJANGO_SETTINGS_MODULE environment variable controls this.
    development.py sets it automatically via manage.py (see development.py).
    production.py is set via the .env file on the VM:
        DJANGO_SETTINGS_MODULE=config.settings.production

WHAT GOES HERE vs IN ENVIRONMENT-SPECIFIC FILES:
    base.py:         installed apps, middleware, auth, JWT, Celery config,
                     REST framework, anything that never changes between envs
    development.py:  DEBUG=True, local DB, local Redis, relaxed CORS/CSRF
    production.py:   DEBUG=False, Azure DB, Azure Redis, strict security,
                     Azure Blob Storage for media
=============================================================================
"""

from pathlib import Path
from datetime import timedelta
import os
from dotenv import load_dotenv
import sys

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent.parent

MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
STATIC_URL = 'static/'
# Where collectstatic puts files — Nginx serves from here
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

SECRET_KEY = os.environ.get("SECRET_KEY")

# =============================================================================
# Installed apps — same in all environments
# =============================================================================
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    "imagekit",
    'rest_framework',
    'rest_framework_simplejwt',
    'users',
    "rest_framework_simplejwt.token_blacklist",
    "corsheaders",
    "catalog",
    "django_filters",
    "carts",
    "orders",
    "payments",
    "django_cryptography",
    "django_extensions",
    # Added for Azure Blob Storage (media files in production)
    # storages is imported but only activated in production.py
    "storages",
]

# =============================================================================
# Middleware — same in all environments
# =============================================================================
MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",  # must be first
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'
AUTH_USER_MODEL = 'users.User'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# =============================================================================
# Database — reads from environment variables in all environments
# Development .env points at local postgres container
# Production .env points at Azure PostgreSQL Flexible Server
# =============================================================================
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("POSTGRES_DB"),
        "USER": os.environ.get("POSTGRES_USER"),
        "PASSWORD": os.environ.get("POSTGRES_PASSWORD"),
        "HOST": os.environ.get("POSTGRES_HOST"),
        "PORT": os.environ.get("POSTGRES_PORT", "5432"),
        # Production adds SSL options — see production.py
    }
}

# =============================================================================
# Cache — reads REDIS_URL from environment
# Development: redis://redis:6379/1 (local container)
# Production:  rediss://<azure-redis-host>:6380/0 (Azure Cache for Redis, SSL)
# =============================================================================
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": os.environ.get("REDIS_URL", "redis://redis:6379/1"),
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        }
    }
}

# =============================================================================
# Authentication
# =============================================================================
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "AUTH_HEADER_TYPES": ("Bearer",),
}

# =============================================================================
# REST Framework
# =============================================================================
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.OrderingFilter",
        "rest_framework.filters.SearchFilter",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 12,
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": "80/minute",
        "user": "120/minute",
    },
}

# =============================================================================
# Email
# =============================================================================
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
DEFAULT_FROM_EMAIL = "no-reply@example.local"
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD")

# Updated in production.py to point at the real domain
FRONTEND_PASSWORD_RESET_URL = os.environ.get(
    "FRONTEND_PASSWORD_RESET_URL",
    "http://localhost:5173/reset-confirm"
)

# =============================================================================
# Third party keys — all read from environment in every env
# =============================================================================
GEOAPIFY_API_KEY = os.environ.get("GEOAPIFY_API_KEY")
RECAPTCHA_SECRET_KEY = os.environ.get("RECAPTCHA_SECRET_KEY")
GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET")
STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY", "")
STRIPE_PUBLIC_KEY = os.getenv("STRIPE_PUBLIC_KEY", "")
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET", "")
CRYPTOGRAPHY_KEY = os.getenv("CRYPTOGRAPHY_KEY")

# =============================================================================
# Celery — broker URL read from environment
# Development: amqp://guest:guest@rabbitmq:5672// (local container)
# Production:  amqp://guest:guest@<rabbitmq-vm-private-ip>:5672//
# =============================================================================
CELERY_BROKER_URL = os.environ.get(
    "CELERY_BROKER_URL",
    "amqp://guest:guest@localhost:5672//"
)
CELERY_RESULT_BACKEND = "rpc://"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TASK_ACKS_LATE = True
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TIMEZONE = "UTC"

# =============================================================================
# Internationalisation
# =============================================================================
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# =============================================================================
# Test detection — disables throttling during pytest runs
# =============================================================================
TESTING = 'test' in sys.argv or 'pytest' in sys.modules

if TESTING:
    REST_FRAMEWORK = {
        **REST_FRAMEWORK,
        'DEFAULT_THROTTLE_CLASSES': [],
        'DEFAULT_THROTTLE_RATES': {},
    }