from rest_framework import generics, permissions, status
from .models import Order, ShippingOption
from .serializers import OrderSerializer, ShippingOptionSerializer

from django.utils.dateparse import parse_date
from django.db.models import Q

from django.utils import timezone
from datetime import timedelta

from rest_framework.response import Response
from rest_framework.views import APIView

import logging

from .utils import send_order_cancellation_email

import stripe
from django.conf import settings
from payments.models import Payment
from rest_framework import status
from django.db import transaction

stripe.api_key = settings.STRIPE_SECRET_KEY
logger = logging.getLogger(__name__)
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle

class OrderCreateAnonThrottle(AnonRateThrottle):
    scope = 'order_create_anon'
    rate = "5/minute"

class OrderCreateUserThrottle(UserRateThrottle):
    scope = 'order_create_user'
    rate = "5/minute"

class OrderCancelAnonThrottle(AnonRateThrottle):
    scope = 'order_cancel_anon'
    rate = "5/minute"

class OrderCancelUserThrottle(UserRateThrottle):
    scope = 'order_cancel_user'
    rate = "5/minute"


class PendingOrderView(APIView):
    permission_classes = [permissions.AllowAny]
    pagination_class = None
    serializer_class = OrderSerializer

    def get(self, request):
        user = request.user if request.user.is_authenticated else None
        guest_uuid = request.COOKIES.get("guest_uuid")
        #logger.info("PENDING ORDER guest id: ", guest_uuid)

        if user:
            order = Order.objects.filter(user=user, status="pending").order_by('-created_at').first()
        elif guest_uuid:
            order = Order.objects.filter(guest_uuid=guest_uuid, status="pending").order_by('-created_at').first()
        
        if not order:
            return Response({"detail": "No active order"}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = OrderSerializer(order)
        return Response(serializer.data)

class OrderListCreateView(generics.ListCreateAPIView):
    pagination_class = None
    permission_classes = [permissions.AllowAny]
    serializer_class = OrderSerializer
    throttle_classes = [
        OrderCreateAnonThrottle,
        OrderCreateUserThrottle,
    ]

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return Order.objects.none()
        
        queryset = Order.objects.filter(user=user)
        status_param = self.request.query_params.get("status")
        
        if status_param:
            queryset = queryset.filter(status=status_param)

        from_date_str = self.request.query_params.get("from")
        to_date_str = self.request.query_params.get("to")

        if from_date_str:
            # 1. Parse the 'from' string into a naive date object
            parsed_date = parse_date(from_date_str)
            
            # 2. Combine the date with a time (00:00:00) and make it timezone aware
            # This sets the filter to the very beginning of the "from" day.
            from_datetime_aware = timezone.make_aware(
                timezone.datetime.combine(parsed_date, timezone.datetime.min.time())
            )
            queryset = queryset.filter(created_at__gte=from_datetime_aware)

        if to_date_str:
            # 1. Parse the 'to' string into a naive date object
            parsed_date = parse_date(to_date_str)

            # 2. Convert to aware datetime set to the END of the "to" day
            # We combine with max time (23:59:59.999...) and make it aware.
            # A cleaner way is to combine with min time and add one day (less error-prone).
            to_datetime_aware = timezone.make_aware(
                timezone.datetime.combine(parsed_date, timezone.datetime.min.time())
            ) + timedelta(days=1)
            
            # Use __lt (less than) the start of the next day, which includes all of the 'to' day.
            queryset = queryset.filter(created_at__lt=to_datetime_aware)

        return queryset.order_by("-created_at")

    # ...


    def perform_create(self, serializer):
        serializer.save()


class OrderDetailView(generics.RetrieveAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)
    
class ShippingOptionListView(generics.ListAPIView):
    pagination_class = None
    
    queryset = ShippingOption.objects.all()
    permission_classes = [permissions.AllowAny]
    serializer_class = ShippingOptionSerializer
    

class OrderCancelView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [
        OrderCancelAnonThrottle,
        OrderCancelUserThrottle,
    ]

    def post(self, request, pk):
        order = None
        
        try:
            if request.user.is_authenticated:
                order = Order.objects.get(pk=pk, user=request.user)
            else:
                guest_uuid = request.COOKIES.get("guest_uuid")
                
                if not guest_uuid:
                    return Response(
                        {"detail": "Authentication required or missing guest ID."}, 
                        status=status.HTTP_403_FORBIDDEN
                    )
                    
                order = Order.objects.get(pk=pk, guest_uuid=guest_uuid)
                
        except Order.DoesNotExist:
            return Response({"detail": "Order not found."}, status=status.HTTP_404_NOT_FOUND)
        
        with transaction.atomic():
            ALLOWED_STATUSES = ["pending", "paid"]
        
            if not request.user.is_authenticated and order.status == "paid":
                return Response(
                    {"detail": "Paid orders can only be cancelled by logged-in users."}, 
                    status=status.HTTP_403_FORBIDDEN
                )
            
            if order.status not in ALLOWED_STATUSES:
                return Response(
                    {"detail": f"Order cannot be cancelled at status '{order.status}'."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            payment = getattr(order, "payment", None)

            if order.status == "paid" and payment and payment.stripe_payment_intent:
                try:
                    refund = stripe.Refund.create(
                        payment_intent=payment.stripe_payment_intent,
                        reason="requested_by_customer"
                    )

                    order.status = "refunded"
                    payment.status = "refunded"
                    payment.set_raw_response = refund
                    payment.save(update_fields=["status", "raw_response", "updated_at"])
                    order.save(update_fields=["status", "updated_at"])

                    for item in order.items.select_related("book"):
                        item.book.stock_quantity += item.quantity
                        item.book.sold_count -= item.quantity
                        item.book.save(update_fields=["stock_quantity", "sold_count"])

                    #COMMENTED DURING DEV
                    send_order_cancellation_email(order)

                    return Response(
                            {"detail": "Order refunded successfully."},
                            status=status.HTTP_200_OK,
                        )
                except stripe.errors.StripeError as e:
                    return Response(
                        {"detail": f"Stripe refund failed: {str(e)}"},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                
            order.status = "cancelled"
            order.save(update_fields=["status", "updated_at"])

            if payment:
                payment.status = "canceled"
                payment.save(update_fields=["status", "updated_at"])

            # Restock items
            for item in order.items.select_related("book"):
                item.book.stock_quantity += item.quantity
                item.book.sold_count -= item.quantity
                item.book.save(update_fields=["stock_quantity", "sold_count"])

            #COMMENTED DURING DEV
            send_order_cancellation_email(order)

            return Response({"detail": "Order cancelled successfully."}, status=status.HTTP_200_OK)