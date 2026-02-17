from django.db import models
import uuid
from decimal import Decimal
from django.conf import settings
from django.db import models
from django.utils import timezone
from catalog.models import Book


class Cart(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="carts"
    )
    guest_uuid = models.UUIDField(null=True, blank=True, db_index=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["user"]),
            models.Index(fields=["guest_uuid"]),
        ]

    def __str__(self):
        return f"Cart {self.id} (user={self.user or 'guest'})"

    @property
    def total(self) -> Decimal:
        total = Decimal("0.00")
        for item in self.items.all():
            total += item.subtotal
        return total

    def item_count(self) -> int:
        return sum(i.quantity for i in self.items.all())


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, related_name="items", on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)  # price snapshot
    added_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ("cart", "book")

    def __str__(self):
        return f"{self.book.title} x{self.quantity}"

    @property
    def subtotal(self) -> Decimal:
        return (self.unit_price * self.quantity).quantize(self.unit_price)
