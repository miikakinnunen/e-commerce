from celery import shared_task
from django.utils import timezone
from django.db import transaction
import logging

from .models import Order
from catalog.models import Book

from django.db.models import F
from datetime import timedelta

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

@shared_task
def simulate_shipment():
    logger.info("Starting order process simulation...")
    cutoff_time = timezone.now() - timedelta(minutes=5)

    orders_to_update = Order.objects.filter(
        status__in=["paid", "processed"],
        updated_at__lt=cutoff_time,  
    )

    processed_to_shipped_count = orders_to_update.filter(status="processed").update(
        status="shipped",
        updated_at=timezone.now() 
    )

    paid_to_processed_count = orders_to_update.filter(status="paid").update(
        status="processed",
        updated_at=timezone.now() 
    )
    
    logger.info("Shipment Simulation Complete:")
    logger.info(f"{paid_to_processed_count} orders moved to 'processed'.")
    logger.info(f"{processed_to_shipped_count} orders moved to 'shipped'.")
