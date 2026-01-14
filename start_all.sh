#!/bin/bash
echo "Starting RabbitMQ..."
docker run -d --rm --name rabbitmq \
  -p 5672:5672 -p 15672:15672 \
  -e RABBITMQ_DEFAULT_USER=guest -e RABBITMQ_DEFAULT_PASS=guest \
  rabbitmq:3-management



echo "Starting Django backend..."
cd backend
source venv/bin/activate 
python manage.py runserver_plus   --cert-file certs/cert.pem   --key-file certs/key.pem &

echo "Starting Celery worker..."
#export CELERY_BROKER_URL=amqp://guest:guest@localhost:5672//
celery -A config beat --loglevel=info &
celery -A config worker --loglevel=info &

echo "Staring Stripe listen..."
cd ..
stripe listen --forward-to https://localhost:8000/api/payments/webhook/ --skip-verify &

echo "Starting frontend..."
cd frontend
npm run dev 
