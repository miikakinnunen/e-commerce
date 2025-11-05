pip install stripe

npm install @stripe/stripe-js

sign up for stripe, you can skip setting up account but go to sandbox mode



**stripe cli**

Follow OS specific instructions: https://docs.stripe.com/stripe-cli/install?install-method=linux

`stripe listen --forward-to localhost:8000/api/payments/webhook/`

```

docker run -d --name rabbitmq \
  -p 5672:5672 -p 15672:15672 \
  -e RABBITMQ_DEFAULT_USER=guest -e RABBITMQ_DEFAULT_PASS=guest \
  rabbitmq:3-management


```

http://localhost:15672 rabbit ui

```

# ensure env var points to broker if needed
export CELERY_BROKER_URL=amqp://guest:guest@localhost:5672//
celery -A config worker --loglevel=info

```