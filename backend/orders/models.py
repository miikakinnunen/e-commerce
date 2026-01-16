from django.db import models
from django.conf import settings
from django.utils import timezone
from decimal import Decimal

from catalog.models import Book
from users.models import UserAddress

from datetime import timedelta

from django_cryptography.fields import encrypt

class ShippingOption(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    estimated_days = models.PositiveIntegerField(default=3)

    def __str__(self):
        return f"{self.name} (${self.price})"

class Order(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending Payment"),
        ("processed", "Order Processed"),
        ("paid", "Payment Successful"),
        ("failed", "Payment Failed"),
        ("shipped", "Shipped"),
        ("cancelled", "Cancelled"),
        ("refunded", "Refunded"),
        ("partially_refunded", "Partially Refunded"),
    ]
    shipping_option = models.ForeignKey(
        ShippingOption,
        on_delete=models.SET_NULL,
        null=True,
        blank=True, 
        related_name="orders",
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="orders"
    )
    guest_uuid = models.UUIDField(null=True, blank=True, db_index=True)

    # 🔐 Encrypted customer data
    email = encrypt(models.EmailField())
    first_name = encrypt(models.CharField(max_length=150))
    last_name = encrypt(models.CharField(max_length=150))
    tracking_number = encrypt(models.CharField(max_length=100, blank=True, null=True))

    shipping_address = models.ForeignKey(
        UserAddress,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="orders"
    )

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total_refunded = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    def set_expiration(self, minutes=30):
        self.expires_at = timezone.now() + timedelta(minutes=minutes)
        self.save(update_fields=["expires_at"])

    def __str__(self):
        return f"Order {self.id} - {self.email} ({self.status})"

    def recalc_total(self):
        total = sum((item.subtotal for item in self.items.all()), Decimal("0.00"))
        self.total = total
        self.save(update_fields=["total"])
        return total


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    refunded_qty = models.PositiveIntegerField(default=0)

    @property
    def subtotal(self):
        return (self.unit_price * self.quantity).quantize(self.unit_price)

    def __str__(self):
        return f"{self.book.title} x{self.quantity}"
    


