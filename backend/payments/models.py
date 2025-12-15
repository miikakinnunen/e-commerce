# payments/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone
from decimal import Decimal
from orders.models import Order
from django_cryptography.fields import encrypt
import json

class Payment(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("succeeded", "Succeeded"),
        ("failed", "Failed"),
        ("requires_action", "Requires Action"),
        ("canceled", "Canceled"),
        ("refunded", "Refunded"),
        ("partyally_refunded", "Partially Refunded"),
    ]

    order = models.OneToOneField(Order, related_name="payment", on_delete=models.CASCADE)
    stripe_payment_intent = models.CharField(max_length=255, unique=True)
    #payment_method = models.CharField(max_length=50, blank=True, null=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=10, default="eur")
    status = models.CharField(max_length=32, choices=STATUS_CHOICES, default="pending")
    #raw_response = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    #encrypted fields
    #stripe_payment_intent = encrypt(models.CharField(max_length=255, unique=True))
    payment_method = encrypt(models.CharField(max_length=50, blank=True, null=True))
    raw_response = encrypt(models.TextField(null=True, blank=True))

    def set_raw_response(self, data: dict):
        self.raw_response = json.dumps(data)

    def get_raw_response_safe(self):
        try:
            return self.get_raw_response()
        except Exception:
            return {}

    def __str__(self):
        return f"Payment {self.id} for Order {self.order.id} ({self.status})"
