from celery import shared_task
from django.utils import timezone
from django.db import transaction
import logging

from .models import Order
from catalog.models import Book

logger = logging.getLogger(__name__)

@shared_task
def cleanup_expired_orders():
    
    now = timezone.now()
    expired_orders = Order.objects.filter(
        status__in=["pending", "failed"], 
        expires_at__isnull=False,
        expires_at__lt=now
    )

    logger.info("Cleanup task running: found %s expired orders", expired_orders.count())

    for order in expired_orders:
        with transaction.atomic():
            logger.info(f"Expiring order {order.id} ({order.email})")
            order.status = "canceled"
            order.save(update_fields=["status"])

            for item in order.items.select_related("book"):
                book = item.book
                book.stock_quantity += item.quantity
                book.save(update_fields=["stock_quantity"])
                logger.info(f"Restocked {item.quantity} of {book.title}")

    logger.info("Cleanup task completed.")