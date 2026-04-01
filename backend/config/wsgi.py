"""
WSGI config for config project.
=============================================================================
CHANGED: default settings module now points at development.py
On the production VM the .env sets DJANGO_SETTINGS_MODULE=config.settings.production
which overrides this before Gunicorn starts.
=============================================================================
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')

application = get_wsgi_application()