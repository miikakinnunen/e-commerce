from rest_framework import serializers
from .models import Order, OrderItem, ShippingOption
from users.models import UserAddress
from users.serializers import UserAddressSerializer
from catalog.models import Book
from carts.models import Cart

from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.core.mail import EmailMultiAlternatives

from django.db import transaction



class ShippingOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShippingOption
        fields = ["id", "name", "description", "price", "estimated_days"]


class OrderItemSerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source="book.title", read_only=True)
    book_image = serializers.ImageField(source="book.image", read_only=True)

    class Meta:
        model = OrderItem
        fields = ["id", "book", "book_title", "book_image", "quantity", "unit_price", "subtotal"]
        read_only_fields = ["unit_price", "subtotal"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    shipping_address = UserAddressSerializer(required=False)
    shipping_option = ShippingOptionSerializer(read_only=True)
    shipping_option_id = serializers.PrimaryKeyRelatedField(
        source="shipping_option",
        queryset=ShippingOption.objects.all(),
        write_only=True,
        required=True,
    )


    class Meta:
        model = Order
        fields = [
            "id",
            "user",
            "email",
            "first_name",
            "last_name",
            "shipping_address",
            "status",
            "total",
            "items",
            "created_at",
            "shipping_option",
            "shipping_option_id",
            "tracking_number",
            "guest_uuid",

        ]
        read_only_fields = ["status", "total", "created_at", "user"]

    def validate(self, data):
        
        # Ensure shipping address completeness at checkout
        addr_data = data.get("shipping_address")
        if addr_data:
            required = ["address_line1", "city", "postal_code", "country"]
            missing = [f for f in required if not addr_data.get(f)]
            if missing:
                raise serializers.ValidationError(
                    {"shipping_address": f"Incomplete: missing {', '.join(missing)}"}
                )
            
        shipping_option = data.get("shipping_option")

        
        
        if not shipping_option:
            raise serializers.ValidationError("Shipping action is required")
        
        if not shipping_option.price:
            raise serializers.ValidationError("Invalid shipping price")
        
        return data
    
    def send_order_confirmation(self, order):
        subject = f"Your Order Confirmation (#{order.id})"
        from_email = settings.DEFAULT_FROM_EMAIL
        to = [order.email]

        context = {"order": order}

        text_content = render_to_string("emails/order_confirmation.txt", context)
        html_content = render_to_string("emails/order_confirmation.html", context)

        email = EmailMultiAlternatives(subject, text_content, from_email, to)
        email.attach_alternative(html_content, "text/html")
        email.send()

    def create(self, validated_data):
        request = self.context.get("request")
        user = request.user if request and request.user.is_authenticated else None


        address_data = validated_data.pop("shipping_address", None)
        shipping_option = validated_data.pop("shipping_option", None)

        with transaction.atomic():
            if address_data:
                if user:
                    address = UserAddress.objects.create(user=user, **address_data)
                    order = Order.objects.create(user=user, shipping_address=address, shipping_option=shipping_option, **validated_data)
                else:
                    address = UserAddress.objects.create(**address_data)
                    guest_uuid = request.COOKIES.get("guest_uuid")
                    order = Order.objects.create(guest_uuid=guest_uuid, shipping_address=address, shipping_option=shipping_option, **validated_data)
            else:
                address = None

            #order = Order.objects.create(user=user, shipping_address=address, shipping_option=shipping_option, **validated_data)
            order.set_expiration(minutes=3)
            
            # Copy items from cart
            cart = Cart.objects.filter(user=user).first() if user else None
            if not cart:
                if not guest_uuid:
                    guest_uuid = request.COOKIES.get("guest_uuid")
                cart = Cart.objects.filter(guest_uuid=guest_uuid).first()

            if not cart or not cart.items.exists():
                raise serializers.ValidationError("Cart is empty.")
            
            ### Stock validation
            for item in cart.items.select_related("book"):
                    book = Book.objects.select_for_update().get(pk=item.book.pk)

                    if book.stock_quantity < item.quantity:
                        raise serializers.ValidationError(
                            f"Not enough stock for '{book.title}'. Available: {book.stock_quantity}"
                        )

                    # Deduct stock immediately (reservation)
                    book.stock_quantity -= item.quantity
                    book.sold_count += item.quantity
                    book.save(update_fields=["stock_quantity", "sold_count"])

                    OrderItem.objects.create(
                    order=order,
                    book=item.book,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                )
            ########
            

            # Handled in stock validation (above)
            # for item in cart.items.all():
            #     OrderItem.objects.create(
            #         order=order,
            #         book=item.book,
            #         quantity=item.quantity,
            #         unit_price=item.unit_price,
            #     )

            order.recalc_total()
            if shipping_option:
                order.total += shipping_option.price
                order.save(update_fields=["total"])

            # Optionally clear cart after checkout
            cart.items.all().delete()
        
        #COMMENTED FOR DEV
        #self.send_order_confirmation(order)

        return order
