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
    permission_classes = [permissions.AllowAny]  # allow guests if your workflow supports guest orders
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
        # assume order.total is Decimal with 2 decimals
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
                    currency="eur",  # make configurable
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
            logger.error("Stripe API connection failed: %s", e)
            return Response(
                {"detail": "Payment service is temporarily unavailable due to a network error. Please try again shortly."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        except Exception as e:
            # Handle any other Stripe API errors or unexpected exceptions
            logger.exception("An error occurred during Stripe Payment Intent processing")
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
        print("PAYLOAD: ", payload)
        sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")
        webhook_secret = settings.STRIPE_WEBHOOK_SECRET
        #logger.info("VIEW PAYLOAD: %s", payload)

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
        data = event["data"]["object"] # 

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





# @method_decorator(csrf_exempt, name="dispatch")  # Stripe signs webhooks; CSRF not required
# class StripeWebhookView(APIView):
#     """
#     Endpoint to receive Stripe webhooks and update order/payment records.
#     Configure Stripe webhook endpoint in Stripe dashboard to point here.
#     """
#     permission_classes = [permissions.AllowAny]

#     def post(self, request, *args, **kwargs):
#         payload = request.body
#         sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")
#         webhook_secret = settings.STRIPE_WEBHOOK_SECRET
#         event = None

#         try:
#             if webhook_secret:
#                 event = stripe.Webhook.construct_event(payload, sig_header, webhook_secret)
#             else:
#                 # unsafe: only for dev if no webhook secret provided
#                 logger.info("UNSAFE VERIFICATION SKIP")
#                 event = stripe.Event.construct_from(json.loads(payload), stripe.api_key)
#         except ValueError as e:
#             logger.exception("Invalid payload")
#             return Response(status=400)
#         except stripe.error.SignatureVerificationError as e:
#             logger.exception("Invalid signature")
#             return Response(status=400)

#         # Handle the event types we care about
#         typ = event["type"]
#         data = event["data"]["object"]
#         #logger.info(f"Stripe webhook received: {typ}")

#         try:
#             if typ in ("payment_intent.succeeded", "payment_intent.payment_failed", "payment_intent.requires_action", "payment_intent.canceled"):
#                 pi_id = data.get("id")
#                 payment = Payment.objects.filter(stripe_payment_intent=pi_id).first()
#                 # If not found, try matching by metadata.order_id
#                 if not payment and data.get("metadata", {}).get("order_id"):
#                     from orders.models import Order as OrderModel
#                     order_id = data["metadata"]["order_id"]
#                     order = OrderModel.objects.filter(pk=order_id).first()
#                     if order:
#                         payment, _ = Payment.objects.get_or_create(order=order, defaults={
#                             "stripe_payment_intent": pi_id,
#                             "amount": order.total,
#                             "currency": "eur",
#                         })

#                 if not payment:
#                     logger.warning("Payment record not found for PaymentIntent %s", pi_id)
#                 else:
#                     # Update raw response and status
#                     payment.raw_response = data
#                     payment.status = data.get("status") or payment.status
#                     charges = data.get("charges", {}).get("data", [])
#                     if charges and "payment_method_details" in charges[0]:
#                         details = charges[0]["payment_method_details"]
#                         pm_type = details.get("type")
#                         if pm_type:
#                             logger.info("payment method found: ", pm_type)
#                             payment.payment_method = pm_type

#                     payment.save(update_fields=["raw_response", "status", "updated_at", "payment_method"])

#                     # Update order status according to payment outcome
#                     order = payment.order
#                     if typ == "payment_intent.succeeded":
#                         order.status = "paid"
#                         order.save(update_fields=["status"])
#                         send_order_confirmation(order, True)
#                         # you may send confirmation email here or trigger background job
#                     elif typ == "payment_intent.payment_failed":
#                         order.status = "failed"
#                         order.save(update_fields=["status"])
#                         #send_order_confirmation(order, False)
#                     elif typ == "payment_intent.canceled":
#                         order.status = "cancelled"
#                         order.save(update_fields=["status"])
#                     elif typ == "payment_intent.requires_action":
#                         order.status = "pending"
#                         order.save(update_fields=["status"])

#             elif typ == "charge.failed":
#                 # Handle charge failures specifically (e.g. card declined, expired)
#                 #logger.info("charge failed type: ", typ)
#                 charge = data
#                 pi_id = charge.get("payment_intent")
#                 failure_code = charge.get("failure_code")
#                 failure_message = charge.get("failure_message")
#                 payment = Payment.objects.filter(stripe_payment_intent=pi_id).first()

#                 if payment:
#                     payment.status = "failed"
#                     payment.raw_response = data
#                     payment.save(update_fields=["status", "raw_response", "updated_at"])

#                     order = payment.order
#                     order.status = "failed"
#                     order.save(update_fields=["status"])

#                     # Customize error reason
#                     reason_map = {
#                         "card_declined": "Your card was declined.",
#                         "expired_card": "Your card has expired.",
#                         "incorrect_number": "Invalid card number.",
#                         "insufficient_funds": "Insufficient funds.",
#                         "processing_error": "Payment processing error. Please try again.",
#                     }
#                     user_friendly_reason = reason_map.get(failure_code, "Payment failed.")

#                     # Send email with failure reason
#                     #send_order_confirmation(order, False)
#                     #logger.info("user friendly: ", user_friendly_reason)
#                     logger.warning(
#                         f"Payment failed for order {order.id}: {failure_code} ({failure_message})"
#                     )

#             else:
#                 # Log unexpected events
#                 logger.info(f"Unhandled Stripe event type: {typ}")
#         except Exception:
#             logger.exception("Failed handling stripe webhook")
#             return Response(user_friendly_reason, status=500)

#         return Response(status=200)
