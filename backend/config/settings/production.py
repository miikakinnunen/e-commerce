"""
=============================================================================
config/settings/production.py
=============================================================================
Production settings — used when deployed to Azure.

HOW TO ACTIVATE:
    Set in the backend VM's .env file:
        DJANGO_SETTINGS_MODULE=config.settings.production

    Terraform writes this into /app/.env automatically.

WHAT THIS FILE DOES:
    - Imports everything from base.py
    - Sets DEBUG=False
    - Locks down ALLOWED_HOSTS to the Application Gateway's domain/IP
    - Enforces HTTPS via HSTS and secure cookies
    - Adds SSL options to the database connection (Azure requires SSL)
    - Configures Azure Blob Storage for media files
    - Tightens CORS and CSRF to only the real frontend origin
    - Reduces logging verbosity (only warnings and errors)

ENVIRONMENT VARIABLES REQUIRED IN PRODUCTION (not needed in dev):
    DJANGO_SETTINGS_MODULE=config.settings.production
    ALLOWED_HOSTS_EXTRA          — comma-separated extra hosts (App Gateway IP/domain)
    AZURE_STORAGE_ACCOUNT_NAME   — Azure Blob Storage account name
    AZURE_STORAGE_ACCOUNT_KEY    — Azure Blob Storage account key
    AZURE_MEDIA_CONTAINER        — container name for media files (e.g. "media")
    FRONTEND_URL                 — full URL of the frontend (e.g. https://myapp.com)
=============================================================================
"""

from .base import *

# =============================================================================
# Core
# =============================================================================
DEBUG = False

# =============================================================================
# Allowed hosts
# =============================================================================
# Base hosts always allowed
_base_hosts = ["127.0.0.1", "localhost"]

# Extra hosts injected by Terraform at deploy time (Application Gateway IP/domain)
# Format in .env: ALLOWED_HOSTS_EXTRA=203.0.113.10,myapp.northeurope.cloudapp.azure.com
_extra = os.environ.get("ALLOWED_HOSTS_EXTRA", "")
_extra_hosts = [h.strip() for h in _extra.split(",") if h.strip()]

ALLOWED_HOSTS = _base_hosts + _extra_hosts

# =============================================================================
# CORS
# =============================================================================
# In production, frontend and backend are behind the same Application Gateway
# on the same domain. All API calls use relative /api paths so there are
# no cross-origin requests at all in the normal flow.
#
# We still list the frontend origin explicitly as a safety net.
# FRONTEND_URL is set in .env by Terraform (e.g. https://203.0.113.10 or https://myapp.com)
# =============================================================================
_frontend_url = os.environ.get("FRONTEND_URL", "")

CORS_ALLOWED_ORIGINS = [o for o in [_frontend_url] if o]
CORS_ALLOW_CREDENTIALS = True

# =============================================================================
# CSRF
# =============================================================================
CSRF_TRUSTED_ORIGINS = [o for o in [_frontend_url] if o]

# =============================================================================
# Security — enforce HTTPS strictly
# =============================================================================
# SECURE_SSL_REDIRECT: Django redirects all HTTP → HTTPS
# But since Nginx → Gunicorn is plain HTTP internally, and Django sees HTTP,
# we rely on the X-Forwarded-Proto header from Nginx instead.
# Set to False to avoid redirect loops — HSTS handles enforcement at browser level.
SECURE_SSL_REDIRECT = False
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# HSTS: tells browsers to always use HTTPS for this domain for 1 year
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# Cookies only sent over HTTPS
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# =============================================================================
# Database — add SSL requirement for Azure PostgreSQL
# =============================================================================
# Azure Database for PostgreSQL requires SSL connections.
# We update the default database config from base.py to add SSL options.
# =============================================================================
DATABASES["default"]["OPTIONS"] = {
    "sslmode": "require",
}

# =============================================================================
# Azure Blob Storage for media files
# =============================================================================
# In development, media files (book images) live on disk in /app/media.
# In production, multiple VMs need to share the same files, so they live
# in Azure Blob Storage instead.
#
# django-storages handles this — it intercepts all file save/read operations
# and routes them to Azure instead of the local filesystem.
#
# Required packages: django-storages[azure] (add to requirements.txt)
# Required env vars: AZURE_STORAGE_ACCOUNT_NAME, AZURE_STORAGE_ACCOUNT_KEY,
#                    AZURE_MEDIA_CONTAINER
# =============================================================================
_azure_storage_account = os.environ.get("AZURE_STORAGE_ACCOUNT_NAME", "")

if _azure_storage_account:
    # Use Azure Blob Storage for media files
    DEFAULT_FILE_STORAGE = "storages.backends.azure_storage.AzureStorage"
    AZURE_ACCOUNT_NAME = _azure_storage_account
    AZURE_ACCOUNT_KEY = os.environ.get("AZURE_STORAGE_ACCOUNT_KEY", "")
    AZURE_CONTAINER = os.environ.get("AZURE_MEDIA_CONTAINER", "media")
    # Media files are publicly readable (book cover images)
    AZURE_CUSTOM_DOMAIN = f"{_azure_storage_account}.blob.core.windows.net"
    MEDIA_URL = f"https://{AZURE_CUSTOM_DOMAIN}/{AZURE_CONTAINER}/"
    # Ensure ImageKit saves processed images to Azure, not local disk
    IMAGEKIT_DEFAULT_FILE_STORAGE = "storages.backends.azure_storage.AzureStorage"

    # Optional: Force ImageKit to generate images at the time of upload 
    # rather than waiting for the first request
    IMAGEKIT_CACHEFILE_DIR = 'cache'
else:
    # Fall back to local storage if Azure storage not configured
    # This allows the VM to work without Blob Storage during initial testing
    pass

# =============================================================================
# Logging — less verbose in production, only warnings and errors
# =============================================================================
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
            'level': 'WARNING',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'WARNING',
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'WARNING',
            'propagate': False,
        },
    },
}