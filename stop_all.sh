#!/bin/bash

echo "--- Stopping Asynchronous Services ---"

# The 2> /dev/null suppresses error messages (like 'No process found').
# The || true ensures the script continues even if a process isn't running.

# 1. Stop Frontend (npm run dev)
echo "Attempting to stop frontend (npm run dev)..."
pkill -f "npm run dev" 2> /dev/null || true

# 2. Stop Django backend
echo "Attempting to stop Django backend (runserver)..."
pkill -f "manage.py runserver_plus" 2> /dev/null || true

# 3. Stop Celery worker
echo "Attempting to stop Celery worker..."
# Note: Use 'celery -A config' or whatever module name you used in the command
pkill -f "celery -A config worker" 2> /dev/null || true

# 4. Stop Stripe Webhook Listener (NEW STEP)
echo "Attempting to stop Stripe CLI listener..."
pkill -f "stripe listen --forward-to" 2> /dev/null || true

# 5. Stop and Remove RabbitMQ Docker container
echo "Attempting graceful stop of RabbitMQ container..."

# 6. Stop Celery beat
echo "Attempting to stop Celery beat..."
pkill -f "celery -A config beat" 2> /dev/null || true

# We use -t 1 to force the stop after 1 second, preventing the hang.
docker stop -t 1 rabbitmq 2> /dev/null || true

# We remove the container so it can be re-run with fresh settings next time.
docker rm rabbitmq 2> /dev/null || true

echo "--- Cleanup Complete. Services should be stopped. ---"
