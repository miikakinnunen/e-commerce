# =============================================================================
# Dockerfile — Backend (Production)
# =============================================================================
# WHAT CHANGED FROM DEV:
#   Dev:  python manage.py runserver_plus (single-threaded dev server with SSL)
#   Prod: Gunicorn (multi-worker production WSGI server) behind Nginx
#
# WHY GUNICORN:
#   - Handles multiple concurrent requests via worker processes
#   - Django's runserver is explicitly not safe for production traffic
#   - Nginx sits in front of Gunicorn handling SSL, static files, and buffering
#
# WHERE THIS RUNS:
#   - On the Backend VM only
#   - Gunicorn binds to port 8000 internally (not exposed to internet)
#   - Nginx on the same VM proxies port 443 → Gunicorn port 8000
#   - Application Gateway proxies internet traffic → Nginx port 443
# =============================================================================

FROM python:3.10-slim

WORKDIR /app

# Install dependencies first (separate layer — cached unless requirements.txt changes)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy all source code into the image
# Local environment files, databases and TLS keys are excluded by .dockerignore.
COPY . .

# =============================================================================
# Collect static files at BUILD TIME
# =============================================================================
# In dev, Django serves static files itself via runserver.
# In production with DEBUG=False, Django refuses to serve static files.
# Nginx serves them instead from this directory.
#
# We set a dummy SECRET_KEY here just to satisfy Django's startup check
# during collectstatic — the real key comes from the environment at runtime.
# =============================================================================
RUN SECRET_KEY=build-time-placeholder python manage.py collectstatic --noinput

RUN chown -R 1000:1000 /app

# =============================================================================
# Gunicorn — production WSGI server
# =============================================================================
# config.wsgi:application = the WSGI entry point Django generated
# --bind 0.0.0.0:8000    = listen on all interfaces, port 8000
# --workers 3            = 3 worker processes (rule of thumb: 2 * CPU cores + 1)
#                          Standard_B1s has 1 core so 3 workers is appropriate
# --timeout 120          = kill workers that take longer than 120s (prevents hangs)
# --access-logfile -     = log to stdout (visible via docker logs)
# --error-logfile -      = same for errors
# =============================================================================
CMD ["gunicorn", "config.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "3", \
     "--timeout", "120", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]