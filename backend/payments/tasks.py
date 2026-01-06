# payments/tasks.py
from celery import shared_task
import logging
from typing import Any, Dict, Optional

from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.db import transaction

from .models import Payment
from orders.models import Order

import json

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def handle_payment_webhook(self, stripe_pi_id: str, event_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Background worker to process Stripe webhook payloads.

    - stripe_pi_id: PaymentIntent id (or payment_intent id)
    - event_type: stripe event type string e.g. "payment_intent.succeeded"
    - payload: the JSON object from Stripe event.data.object (should be JSON-serializable)

    This task is idempotent: it checks current payment.status and avoids re-applying same state.
    Retries on exceptions are enabled (max_retries).
    """
    try:
        logger.info("Processing webhook: PI=%s event=%s", stripe_pi_id, event_type)

        # find Payment by stripe_payment_intent
        payment: Optional[Payment] = Payment.objects.filter(stripe_payment_intent=stripe_pi_id).first()
        order: Optional[Order] = None

        # fallback: try to obtain order id from metadata if Payment not found
        if not payment:
            metadata = payload.get("metadata", {}) if isinstance(payload, dict) else {}
            order_id = metadata.get("order_id")
            if order_id:
                order = Order.objects.filter(pk=order_id).first()
                if order:
                    payment, _ = Payment.objects.get_or_create(
                        order=order,
                        defaults={
                            "stripe_payment_intent": stripe_pi_id,
                            "amount": order.total,
                            "currency": getattr(order, "currency", "eur"),
                            "status": "pending",
                            "raw_response": json.dumps(payload),
                        },
                    )

        if not payment:
            logger.warning("No Payment record found for PI=%s, ignoring.", stripe_pi_id)
            return {"status": "ignored", "reason": "no payment record"}

        # Ensure we have order reference
        order = payment.order

        # Determine new status (prefer payload.status if present)
        new_status = None
        if isinstance(payload, dict):
            new_status = payload.get("status")  # PaymentIntent has status field
        if not new_status:
            # derive from event_type fallback
            new_status = {
                "payment_intent.succeeded": "succeeded",
                "payment_intent.payment_failed": "failed",
                "payment_intent.canceled": "canceled",
                "payment_intent.requires_action": "requires_action",
                "charge.failed": "failed",
            }.get(event_type, payload.get("status") or payment.status)

        # Idempotency guard: if status hasn't changed, skip further actions
        if payment.status == new_status:
            logger.info("Payment %s already at status %s — skipping.", stripe_pi_id, new_status)
            # update raw_response anyway
            payment.set_raw_response = payload
            payment.save(update_fields=["raw_response", "updated_at"])
            return {"status": "ok", "reason": "already_processed"}

        # Save updated raw_response and status atomically and then update order status
        with transaction.atomic():
            payment.set_raw_response = payload
            payment.status = new_status
            # try to record payment method from charges if present
            charges = payload.get("charges", {}).get("data", []) if isinstance(payload, dict) else []
            if charges:
                pm_details = charges[0].get("payment_method_details", {})
                pm_type = pm_details.get("type") if isinstance(pm_details, dict) else None
                if pm_type:
                    payment.payment_method = pm_type
            payment.save(update_fields=["raw_response", "status", "payment_method", "updated_at"])

            # Update order status based on event
            if event_type in ("payment_intent.succeeded", "charge.succeeded"):
                order.status = "paid"
                order.save(update_fields=["status"])
                #logger.info("SETTING STATUS %s", event_type)
                # enqueue email send
                send_payment_email.delay(order.id, True)
            elif event_type in ("payment_intent.payment_failed", "charge.failed"):
                order.status = "failed"
                order.save(update_fields=["status"])
                #logger.info("SETTING STATUS %s", event_type)
                send_payment_email.delay(order.id, False)
            elif event_type == "payment_intent.canceled":
                order.status = "cancelled"
                order.save(update_fields=["status"])
                #logger.info("SETTING STATUS %s", event_type)
                restock_items(order)
            elif event_type == "payment_intent.requires_action":
                order.status = "pending"
                order.save(update_fields=["status"])
                #logger.info("SETTING STATUS %s", event_type)
            else:
                logger.info("Unhandled event type inside task: %s", event_type)

        return {"status": "ok"}
    except Exception as exc:
        logger.exception("Exception while processing webhook PI=%s", stripe_pi_id)
        # retry for transient errors
        try:
            raise self.retry(exc=exc)
        except self.MaxRetriesExceededError:
            logger.error("Max retries exceeded for webhook PI=%s", stripe_pi_id)
            raise

def restock_items(order):
    for item in order.items.all():
        book = item.book
        book.stock_quantity += item.quantity
        book.sold_count -= item.quantity
        logger.info("Restocking %s with quantity of %s", book.title, item.quantity)
        book.save(update_fields=["stock_quantity", "sold_count"])


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def send_payment_email(self, order_id: int, success: bool):
    """
    Simple background email sender for payment success/failure notifications.
    """

    if success:
        status = "been Received!"
    else:
        status = "Failed"

    try:
        order = Order.objects.filter(pk=order_id).first()
        if not order:
            logger.warning("send_payment_email: order not found %s", order_id)
            return {"status": "missing_order"}

        subject = f"Payment {'Succeeded' if success else 'Failed'} for order #{order.id}"
        from_email = settings.DEFAULT_FROM_EMAIL
        to = [order.email]

        context = {"order": order, "status": status}
        text_content = render_to_string("emails/payment_status.txt", context)
        html_content = render_to_string("emails/payment_status.html", context)

        email = EmailMultiAlternatives(subject, text_content, from_email, to)
        email.attach_alternative(html_content, "text/html")
        email.send()
        return {"status": "sent"}
    except Exception as exc:
        logger.exception("Failed to send_payment_email for order %s", order_id)
        try:
            raise self.retry(exc=exc)
        except self.MaxRetriesExceededError:
            logger.error("Max retries exceeded for send_payment_email order %s", order_id)
            raise
