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

logger = logging.getLogger(__name__)

class OrderListCreateView(generics.ListCreateAPIView):
    pagination_class = None
    permission_classes = [permissions.AllowAny]
    serializer_class = OrderSerializer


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
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        try:
            order = Order.objects.get(pk=pk, user=request.user)
        except Order.DoesNotExist:
            return Response({"detail": "Order not found."}, status=status.HTTP_404_NOT_FOUND)

        #  Only allow canceling if its not processed yet
        if order.status not in ["pending", "paid"]:
            return Response(
                {"detail": f"Order cannot be cancelled at status '{order.status}'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Restock items
        for item in order.items.select_related("book"):
            item.book.stock_quantity += item.quantity
            item.book.save(update_fields=["stock_quantity"])

        order.status = "cancelled"
        order.save(update_fields=["status", "updated_at"])

        send_order_cancellation_email(order)

        return Response({"detail": "Order cancelled successfully."}, status=status.HTTP_200_OK)