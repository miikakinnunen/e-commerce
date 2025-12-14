from rest_framework import generics, permissions, filters
from catalog.models import Category, Author, Brand, Book
from orders.models import Order
from django.db.models import Q
from .serializers import (
    AdminCategorySerializer,
    AdminAuthorSerializer,
    AdminBrandSerializer,
    AdminBookSerializer,
    AdminBookCreateUpdateSerializer,
    AdminOrderSerializer,
    AdminOrderUpdateSerializer,
)

import stripe
from django.conf import settings
from payments.models import Payment
from rest_framework import status
from django.db import transaction
from orders.utils import send_order_cancellation_email
from rest_framework.response import Response
from rest_framework.views import APIView

stripe.api_key = settings.STRIPE_SECRET_KEY


class AdminBasePermission(permissions.IsAdminUser):
    """Can extend later for staff roles"""
    pass


# -----------------------------
# CATEGORY CRUD
# -----------------------------
class AdminCategoryListCreateView(generics.ListCreateAPIView):
    pagination_class = None
    queryset = Category.objects.all().order_by("name")
    serializer_class = AdminCategorySerializer
    permission_classes = [AdminBasePermission]


class AdminCategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    pagination_class = None
    queryset = Category.objects.all()
    serializer_class = AdminCategorySerializer
    permission_classes = [AdminBasePermission]


# -----------------------------
# AUTHOR CRUD
# -----------------------------
class AdminAuthorListCreateView(generics.ListCreateAPIView):
    pagination_class = None
    queryset = Author.objects.all().order_by("name")
    serializer_class = AdminAuthorSerializer
    permission_classes = [AdminBasePermission]


class AdminAuthorDetailView(generics.RetrieveUpdateDestroyAPIView):
    pagination_class = None
    queryset = Author.objects.all()
    serializer_class = AdminAuthorSerializer
    permission_classes = [AdminBasePermission]


# -----------------------------
# BRAND CRUD
# -----------------------------
class AdminBrandListCreateView(generics.ListCreateAPIView):
    pagination_class = None
    queryset = Brand.objects.all().order_by("name")
    serializer_class = AdminBrandSerializer
    permission_classes = [AdminBasePermission]


class AdminBrandDetailView(generics.RetrieveUpdateDestroyAPIView):
    pagination_class = None
    queryset = Brand.objects.all()
    serializer_class = AdminBrandSerializer
    permission_classes = [AdminBasePermission]


# -----------------------------
# BOOK CRUD
# -----------------------------
class AdminBookListCreateView(generics.ListCreateAPIView):
    pagination_class = None
    permission_classes = [AdminBasePermission]
    queryset = Book.objects.all().order_by("title")

    filter_backends = [filters.SearchFilter]

    # fields to search through
    search_fields = [
        "title",
        "isbn",
        "authors__name",
        "brand__name",
        "category__name",
        "id"
    ]

    def get_queryset(self):
        qs = Book.objects.all()
        q = self.request.query_params.get("q")

        if q:
            qs = qs.filter(
                Q(title__icontains=q) |
                Q(isbn__iexact=q) |
                Q(id__iexact=q)
            )

        return qs

    def get_serializer_class(self):
        if self.request.method == "POST":
            return AdminBookCreateUpdateSerializer
        return AdminBookSerializer


class AdminBookDetailView(generics.RetrieveUpdateDestroyAPIView, generics.UpdateAPIView):
    pagination_class = None
    permission_classes = [AdminBasePermission]
    queryset = Book.objects.all()

    def get_serializer_class(self):
        if self.request.method in ["PUT", "PATCH"]:
            return AdminBookCreateUpdateSerializer
        return AdminBookSerializer


class AdminOrderView(generics.RetrieveUpdateAPIView):
    queryset = Order.objects.all()
    permission_classes = [AdminBasePermission]
    #serializer_class = AdminOrderSerializer

    def get_serializer_class(self):
        if self.request.method in ["PUT", "PATCH"]:
            return AdminOrderUpdateSerializer
        return AdminOrderSerializer
    

class AdminOrderCancelView(APIView):
    permission_classes = [AdminBasePermission]

    def post(self, request, pk):
        order = None
        
        try:
            order = Order.objects.get(pk=pk)
                
        except Order.DoesNotExist:
            return Response({"detail": "Order not found."}, status=status.HTTP_404_NOT_FOUND)
        
        with transaction.atomic():
            ALLOWED_STATUSES = ["pending", "paid", "shipped"]
        
            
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
                        item.book.save(update_fields=["stock_quantity"])

                    #COMMENTED DURING DEV
                    send_order_cancellation_email(order)

                    return Response(
                            {"detail": "Order refunded successfully.",
                             "status": f"{order.status}"},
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
                item.book.save(update_fields=["stock_quantity"])

            #COMMENTED DURING DEV
            send_order_cancellation_email(order)

            return Response({"detail": "Order cancelled successfully.",
                             "status": f"{order.status}"}, status=status.HTTP_200_OK)


