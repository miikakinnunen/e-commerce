from celery import shared_task
from django.utils import timezone
from django.db import transaction
import logging

from .models import Order
from catalog.models import Book

from django.db.models import F
from datetime import timedelta

import random
import string
from .utils import send_tracking_number_email

logger = logging.getLogger(__name__)

def generate_tracking_code(prefix="TRACK"):
    random_chars = ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))
    formatted_code = f"{prefix}-{random_chars[:4]}-{random_chars[4:8]}-{random_chars[8:]}"
    logger.info(f"RETURNING TRACKING CODE: {formatted_code}")
    return formatted_code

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
    cutoff_time = timezone.now() - timedelta(minutes=2, seconds=45)

 
    
    # 2. Orders currently in 'processed' status that are ready to move to 'shipped'
    orders_to_ship = Order.objects.filter(
        status="processed",
        updated_at__lt=cutoff_time,
    )

    shipped_count = 0
    for order in orders_to_ship:
        # Generate the tracking code for the order being shipped
        tracking_code = generate_tracking_code()
        
        order.status = "shipped"
        order.tracking_number = tracking_code
        order.updated_at = timezone.now()
        order.save(update_fields=['status', 'tracking_number', 'updated_at'])
        send_tracking_number_email(order)
        shipped_count += 1
        logger.info(f"Order {order.id} shipped with tracking code: {tracking_code}")


    paid_to_processed_queryset = Order.objects.filter(
        status="paid",
        updated_at__lt=cutoff_time,
    )
    
    paid_to_processed_count = paid_to_processed_queryset.update(
        status="processed",
        updated_at=timezone.now()
    )


    logger.info("Shipment Simulation Complete:")
    logger.info(f"{paid_to_processed_count} orders moved to 'processed'.")
    logger.info(f"{shipped_count} orders moved to 'shipped' with tracking codes.")



# @shared_task
# def simulate_shipment():
#     logger.info("Starting order process simulation...")
#     cutoff_time = timezone.now() - timedelta(minutes=5)

#     orders_to_update = Order.objects.filter(
#         status__in=["paid", "processed"],
#         updated_at__lt=cutoff_time,  
#     )

#     processed_to_shipped_count = orders_to_update.filter(status="processed").update(
#         status="shipped",
#         updated_at=timezone.now() 
#     )

#     paid_to_processed_count = orders_to_update.filter(status="paid").update(
#         status="processed",
#         updated_at=timezone.now() 
#     )
    
#     logger.info("Shipment Simulation Complete:")
#     logger.info(f"{paid_to_processed_count} orders moved to 'processed'.")
#     logger.info(f"{processed_to_shipped_count} orders moved to 'shipped'.")
