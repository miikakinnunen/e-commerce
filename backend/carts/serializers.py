#carts/serializers.py
from rest_framework import serializers
from catalog.models import Book
from .models import Cart, CartItem
import logging
logger = logging.getLogger(__name__)


class BookSerializer(serializers.ModelSerializer):
    """Lightweight nested serializer to show book info in cart responses."""
    images = serializers.SerializerMethodField()
    
    class Meta:
        model = Book
        fields = ["id", "title", "price", "image", "images"]

    def get_images(self, obj):
        request = self.context.get("request")

        if not obj.image:
            return None

        def abs_url(url):
            return request.build_absolute_uri(url) if request else url

        return {
            "thumbnail": abs_url(obj.image_thumb.url),
            "medium": abs_url(obj.image_medium.url),
            "large": abs_url(obj.image_large.url),
        }


class CartItemSerializer(serializers.ModelSerializer):
    """Represents a single line in the cart."""
    book = BookSerializer(read_only=True)  # nested
    book_id = serializers.PrimaryKeyRelatedField(
        queryset=Book.objects.all(), source="book", write_only=True
    )
    subtotal = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True
    )

    class Meta:
        model = CartItem
        fields = ["id", "book", "book_id", "quantity", "unit_price", "subtotal"]
        read_only_fields = ["unit_price", "subtotal"]

    def create(self, validated_data):
        """
        Create or update CartItem if book already in cart.
        We pull cart instance from serializer context.
        """
        cart = self.context["cart"]
        book = validated_data["book"]
        quantity = validated_data.get("quantity", 1)
        unit_price = book.price
        logger.info(f"Book stock quantity: {book.stock_quantity}")
        if book.stock_quantity < quantity:
            raise serializers.ValidationError(
                f"Not enough stock for '{book.title}'. Currently {book.stock_quantity} copies in stock."
            )

        # Try to get existing item
        item, created = CartItem.objects.get_or_create(
            cart=cart,
            book=book,
            defaults={"quantity": quantity, "unit_price": unit_price},
        )
        if not created:
            # If already exists, increase quantity
            item.quantity += quantity
            item.save()
        return item


class CartSerializer(serializers.ModelSerializer):
    """Represents the entire cart with nested items."""
    items = CartItemSerializer(many=True, read_only=True)
    total = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    item_count = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ["id", "user", "guest_uuid", "items", "total", "item_count"]

    def get_item_count(self, obj):
        return obj.item_count()
