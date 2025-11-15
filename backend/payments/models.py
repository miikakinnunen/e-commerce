# payments/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone
from decimal import Decimal
from orders.models import Order  # adjust import path if different

class Payment(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("succeeded", "Succeeded"),
        ("failed", "Failed"),
        ("requires_action", "Requires Action"),
        ("canceled", "Canceled"),
        ("refunded", "Refunded"),
    ]

    order = models.OneToOneField(Order, related_name="payment", on_delete=models.CASCADE)
    stripe_payment_intent = models.CharField(max_length=255, unique=True)
    payment_method = models.CharField(max_length=50, blank=True, null=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=10, default="eur")
    status = models.CharField(max_length=32, choices=STATUS_CHOICES, default="pending")
    raw_response = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Payment {self.id} for Order {self.order.id} ({self.status})"
