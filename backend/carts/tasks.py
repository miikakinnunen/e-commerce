from celery import shared_task
from django.utils import timezone
from django.db.models import Q
import logging
from catalog.models import Book
from carts.models import Cart
from datetime import timedelta

logger = logging.getLogger(__name__)

@shared_task
def cleanup_expired_carts():
    now = timezone.now()
    empty_cutoff = now - timedelta(minutes=30)
    absolute_cutoff = now - timedelta(hours=48)
    
    condition_empty_and_old = Q(updated_at__lt=empty_cutoff, items__isnull=True)
    condition_very_old = Q(updated_at__lt=absolute_cutoff)
    
    expired_carts_qs = Cart.objects.filter(condition_empty_and_old | condition_very_old)
    
    count, deleted_details = expired_carts_qs.delete()

    logger.info("Cleanup: deleted %s carts (Empty > 30m OR Any > 48h)", count)
    return f"Deleted {count} carts."