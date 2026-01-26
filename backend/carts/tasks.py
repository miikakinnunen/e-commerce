from celery import shared_task
from django.utils import timezone
from django.db import transaction
import logging

from .models import Order
from catalog.models import Book
from carts.models import Cart

from django.db.models import F
from datetime import timedelta

import random
import string
logger = logging.getLogger(__name__)

@shared_task
def cleanup_expired_carts():
    cutoff = timezone.now() - timedelta(minutes=30)
    
    expired_carts_qs = Cart.objects.filter(updated_at__lt=cutoff)
    
    count, deleted_details = expired_carts_qs.delete()

    logger.info("Cleanup task running: deleted %s carts older than %s", count, cutoff)
    return f"Deleted {count} carts."