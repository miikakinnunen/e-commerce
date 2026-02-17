# payments/views.py
import stripe
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from django.shortcuts import get_object_or_404
from .models import Payment
from orders.models import Order
from decimal import Decimal
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import json
import logging
from django.core.mail import EmailMultiAlternatives
from django.core.mail import send_mail
from django.template.loader import render_to_string
from .tasks import handle_payment_webhook

logger = logging.getLogger(__name__)

stripe.api_key = settings.STRIPE_SECRET_KEY

from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
class PaymentUserThrottle(UserRateThrottle):
    scope = 'payment_user_throttle'
    rate = "5/minute"

class PaymentAnonThrottle(AnonRateThrottle):
    scope = 'payment_anon_throttle'
    rate = "3/minute"


def send_order_confirmation(order, success):
        

        if success:
            status = "Succeeded!"
        else:
            status = "Failed"

        

        subject = f"Your Payment has {status} (#{order.id})"
        from_email = settings.DEFAULT_FROM_EMAIL
        to = [order.email]

        context = {"order": order, "status": status}

        text_content = render_to_string("emails/payment_status.txt", context)
        html_content = render_to_string("emails/payment_status.html", context)

        email = EmailMultiAlternatives(subject, text_content, from_email, to)
        email.attach_alternative(html_content, "text/html")
        email.send()

class CreatePaymentIntentView(APIView):
    """
    POST /payments/create-intent/
    Payload: {"order_id": <id>}
    Returns: { client_secret, payment_intent_id }
    """
    permission_classes = [permissions.AllowAny]
    throttle_classes = [
        PaymentAnonThrottle,
        PaymentUserThrottle,
    ]
    

    def post(self, request):
        order_id = request.data.get("order_id")
        if not order_id:
            return Response({"detail": "order_id is required"}, status=status.HTTP_400_BAD_REQUEST)

        order = get_object_or_404(Order, pk=order_id)

        # Ensure order is pending
        if order.status != "pending":
            return Response({"detail": "Order is not pending"}, status=status.HTTP_400_BAD_REQUEST)

        # Calculate amount in cents (Stripe uses smallest currency unit)
        amount_cents = int((order.total * Decimal("100")).quantize(Decimal("1")))

        # Create or reuse PaymentIntent for this order
        try: 
            existing = getattr(order, "payment", None)
            if existing and existing.stripe_payment_intent:
                try:
                    intent = stripe.PaymentIntent.retrieve(existing.stripe_payment_intent)
                    logger.info("REUSING EXISTING INTENT")
                except Exception as e:
                    logger.exception("Failed to retrieve existing PaymentIntent")
                    intent = None
            else:
                intent = None

            if not intent:
                # Create a fresh PaymentIntent
                intent = stripe.PaymentIntent.create(
                    amount=amount_cents,
                    currency="eur",
                    metadata={"order_id": str(order.id)},
                    description=f"Order {order.id} payment",
                    automatic_payment_methods={"enabled": True},
                )

            # Save Payment entry
            payment_obj, _ = Payment.objects.update_or_create(
                order=order,
                defaults={
                    "stripe_payment_intent": intent.id,
                    "amount": order.total,
                    "currency": "eur",
                    "status": intent.status if intent else "pending", 
                    "raw_response": intent,
                }
            )

        except stripe.error.ApiConnectionError as e:
            #  Handle network issues connecting to Stripe
            return Response(
                {"detail": "Payment service is temporarily unavailable due to a network error. Please try again shortly."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        except Exception as e:
            # Handle any other Stripe API errors or unexpected exceptions
            return Response(
                {"detail": "A payment processing error occurred. Please try again."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        # Send client_secret to frontend
        return Response({
            "client_secret": intent.client_secret,
            "payment_intent_id": intent.id,
            "amount": order.total,
            "currency": "eur",
            "order_id": order.id,
        })





@method_decorator(csrf_exempt, name="dispatch")
class StripeWebhookView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        payload = request.body
        sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")
        webhook_secret = settings.STRIPE_WEBHOOK_SECRET

        try:
            if webhook_secret:
                event = stripe.Webhook.construct_event(payload, sig_header, webhook_secret)
            else:
                logger.info("UNSAFE VERIFICATION SKIP")
                event = stripe.Event.construct_from(json.loads(payload), stripe.api_key)
        except ValueError:
            logger.exception("Invalid payload")
            return Response(status=400)
        except stripe.error.SignatureVerificationError:
            logger.exception("Invalid signature")
            return Response(status=400)

        typ = event["type"] 
        data = event["data"]["object"] 

        # payment_intent = event.data.object # contains a stripe.PaymentIntent
        # Extract the PaymentIntent id for the event. Some events include it under different keys:
        pi_id = data.get("id") or data.get("payment_intent") or (data.get("object") and data["object"].get("payment_intent"))

        if not pi_id:
            logger.warning("Webhook received with no payment_intent id: %s", typ)
            return Response(status=200)


        try:
            # `.delay()` schedules the task asynchronously
            handle_payment_webhook.delay(str(pi_id), str(typ), data)
            logger.info("Enqueued payment webhook task for PI=%s event=%s", pi_id, typ)
        except Exception:
            logger.exception("Failed to enqueue payment webhook task")
            return Response(status=500)

        # Return 200 ASAP 
        return Response(status=200)


