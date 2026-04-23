# payments/tasks.py
from celery import shared_task
import logging
from typing import Any, Dict, Optional

from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.db import transaction
from django.db.models import Q

from .models import Payment
from orders.models import Order
from catalog.models import Book

import json

logger = logging.getLogger(__name__)

@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def handle_payment_webhook(self, stripe_pi_id: str, event_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    try:
        logger.info("Processing webhook: PI=%s event=%s", stripe_pi_id, event_type)

        with transaction.atomic():

            metadata = payload.get("metadata", {}) if isinstance(payload, dict) else {}
            order_id = metadata.get("order_id")
            
            if not order_id:
                return {"status": "error", "reason": "no order_id"}

            order = Order.objects.select_for_update().get(pk=order_id)

            payment = Payment.objects.filter(
                Q(stripe_payment_intent=stripe_pi_id) | Q(order=order)
            ).first()

            if not payment:
                payment = Payment.objects.create(
                    order=order,
                    stripe_payment_intent=stripe_pi_id,
                    amount=order.total,
                    currency=getattr(order, "currency", "eur"),
                    status="pending",
                    raw_response=json.dumps(payload),
                )

            
            if not payment:
                logger.warning("No Payment record found for PI=%s, ignoring.", stripe_pi_id)
                return {"status": "ignored", "reason": "no payment record"}

            new_status = payload.get("status") if isinstance(payload, dict) else None
            if not new_status:
                new_status = {
                    "payment_intent.succeeded": "succeeded",
                    "payment_intent.payment_failed": "failed",
                    "payment_intent.canceled": "canceled",
                    "payment_intent.requires_action": "requires_action",
                    "charge.failed": "failed",
                }.get(event_type, payment.status)

            # Guard for race conditions: only update if the current status is still not succeeded
            FINAL_STATES = ["succeeded", "refunded", "canceled", "partially_refunded"]
            
            if payment.status in FINAL_STATES:
                logger.info("Payment %s already in terminal state %s — skipping.", stripe_pi_id, payment.status)
                return {"status": "ok", "reason": "terminal_state_reached"}
            
            # Idempotency guard: if status hasn't changed, skip further actions
            if payment.status == new_status:
                logger.info("Payment %s already at status %s — updating response only.", stripe_pi_id, new_status)
                payment.set_raw_response = payload
                payment.save(update_fields=["raw_response", "updated_at"])
                return {"status": "ok", "reason": "already_processed"}

            # Saves updated raw_response and status atomically and then update order status
            payment.set_raw_response = payload
            payment.status = new_status
            
            charges = payload.get("charges", {}).get("data", []) if isinstance(payload, dict) else []
            if charges:
                pm_details = charges[0].get("payment_method_details", {})
                pm_type = pm_details.get("type") if isinstance(pm_details, dict) else None
                if pm_type:
                    payment.payment_method = pm_type
            
            payment.save(update_fields=["raw_response", "status", "payment_method", "updated_at"])

            # # Update order status based on event
            order = payment.order
            if event_type in ("payment_intent.succeeded", "charge.succeeded"):
                order.status = "paid"
                order.save(update_fields=["status"])
                send_payment_email.delay(order.id, True)
            elif event_type in ("payment_intent.payment_failed", "charge.failed"):
                order.status = "failed"
                order.save(update_fields=["status"])
                send_payment_email.delay(order.id, False)
            elif event_type == "payment_intent.canceled":
                order.status = "cancelled"
                order.save(update_fields=["status"])
                restock_items(order) 
            elif event_type == "payment_intent.requires_action":
                order.status = "pending"
                order.save(update_fields=["status"])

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
        book = Book.objects.select_for_update().get(pk=item.book.pk)
        
        book.stock_quantity += item.quantity
        book.sold_count -= item.quantity
        
        logger.info("Restocking %s: %s kpl", book.title, item.quantity)
        book.save(update_fields=["stock_quantity", "sold_count"])


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def send_payment_email(self, order_id: int, success: bool):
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
