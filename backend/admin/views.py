from rest_framework import generics, permissions, filters
from catalog.models import Category, Author, Brand, Book, Review
from orders.models import Order, OrderItem, ShippingOption
from users.models import User, UserAddress
from django.db.models import Q
from .serializers import (
    AdminCategorySerializer,
    AdminAuthorSerializer,
    AdminBrandSerializer,
    AdminBookSerializer,
    AdminBookCreateUpdateSerializer,
    AdminOrderSerializer,
    AdminOrderUpdateSerializer,
    AdminUserSerializer,
    AdminUserAddressSerializer,
    AdminShippingOptionSerializer,
    AdminReviewSerializer,
    AdminReviewUpdateSerializer,
    AdminBookBulkUploadSerializer,
)

import stripe
from django.conf import settings
from payments.models import Payment
from rest_framework import status
from django.db import transaction
from orders.utils import send_order_cancellation_email
from rest_framework.response import Response
from rest_framework.views import APIView
from decimal import Decimal

import logging
logger = logging.getLogger(__name__)

stripe.api_key = settings.STRIPE_SECRET_KEY

import csv
import io

from rest_framework.parsers import MultiPartParser, FormParser

from rest_framework.throttling import AnonRateThrottle
from django.core.mail import send_mail
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.utils.html import strip_tags

class ContactThrottle(AnonRateThrottle):
    rate ="7/minute"


class ContactSupportView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ContactThrottle]

    def post(self, request):
        name = request.data.get("name", "").strip()
        email = request.data.get("email", "").strip()
        message = request.data.get("message", "").strip()

        # ---- validation ----
        if not name or not email or not message:
            return Response({"detail": "All fields are required."}, status=400)

        if len(name) > 100:
            return Response({"detail": "Name too long."}, status=400)

        try:
            validate_email(email)
        except ValidationError:
            return Response({"detail": "Invalid email address."}, status=400)

        if len(message) < 10:
            return Response({"detail": "Message too short."}, status=400)

        # ---- send email ----
        subject = f"Support request from {name}"

        # HTML Version (Noticeable formatting)
        html_body = f"""
        <div style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; border-left: 5px solid #2563eb; padding-left: 15px;">
            <h2 style="color: #2563eb;">New Support Request</h2>
            <p><strong>From:</strong> {name}</p>
            <p><strong>Email:</strong> <a href="mailto:{email}">{email}</a></p>
            <hr style="border: 0; border-top: 1px solid #eee;" />
            <p><strong>Message:</strong></p>
            <div style="background: #f9f9f9; padding: 15px; border-radius: 5px; font-style: italic;">
                {message}
            </div>
        </div>
        """

        # Plain text version (Fallback for older email clients)
        plain_message = strip_tags(html_body)

        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [settings.EMAIL_HOST_USER],  # admin inbox
            html_message=html_body
        )

        return Response(
            {"detail": "Message sent successfully."},
            status=status.HTTP_200_OK,
        )


class AdminBasePermission(permissions.IsAdminUser):
    """Can extend later for staff roles"""
    pass


class AdminBookBulkUploadView(APIView):
    permission_classes = [AdminBasePermission]

    def post(self, request):
        # ---- CSV upload ----
        if "file" in request.FILES:
            file = request.FILES["file"]
            decoded = file.read().decode("utf-8")
            reader = csv.DictReader(io.StringIO(decoded))

            rows = []
            for row in reader:
                row["authors"] = [a.strip() for a in row["authors"].split(",")]
                rows.append(row)

        # ---- JSON upload ----
        else:
            rows = request.data

            if not isinstance(rows, list):
                return Response(
                    {"detail": "Expected a list of books"},
                    status=status.HTTP_400_BAD_REQUEST
                )

        serializer = AdminBookBulkUploadSerializer(data=rows, many=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {"message": f"{len(rows)} books imported successfully"},
            status=status.HTTP_201_CREATED
        )




# CATEGORY CRUD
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


# REVIEW CRUD
class AdminReviewListView(generics.ListAPIView):
    pagination_class = None
    queryset = Review.objects.filter(approved=False).order_by("created_at")
    serializer_class = AdminReviewSerializer
    permission_classes = [AdminBasePermission]


class AdminReviewUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Review.objects.all()
    serializer_class = AdminReviewUpdateSerializer
    permission_classes = [AdminBasePermission]

    def update(self, request, *args, **kwargs):
        review = self.get_object()

        if not review:
            return Response(
                {"detail": "Could not find review object."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        elif review.approved:
            return Response(
                {"detail": "Review already approved."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        
        return super().update(request, *args, **kwargs)
            


# SHIPPING OPTIONS CRUD
class AdminShippingListCreateView(generics.ListCreateAPIView):
    pagination_class = None
    queryset = ShippingOption.objects.all().order_by("price")
    serializer_class = AdminShippingOptionSerializer
    permission_classes = [AdminBasePermission]

class AdminShippingOptionDetailView(generics.RetrieveUpdateDestroyAPIView):
    pagination_class = None
    queryset = ShippingOption.objects.all()
    serializer_class = AdminShippingOptionSerializer
    permission_classes = [AdminBasePermission]


# AUTHOR CRUD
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


# BRAND CRUD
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
    parser_classes = [MultiPartParser, FormParser]


# BOOK CRUD
class AdminBookListCreateView(generics.ListCreateAPIView):
    pagination_class = None
    permission_classes = [AdminBasePermission]
    parser_classes = [MultiPartParser, FormParser]
    #queryset = Book.objects.all().order_by("title")

    # filter_backends = [filters.SearchFilter]

    # # fields to search through
    # search_fields = [
    #     "title",
    #     "isbn",
    #     "authors__name",
    #     "brand__name",
    #     "category__name",
    #     "id"
    # ]

    def get_queryset(self):
        qs = Book.objects.all()
        q = self.request.query_params.get("q", "").strip()

        if q:
            if q.isdigit():
                qs = qs.filter(
                    Q(id=q) | 
                    Q(isbn=q)
                )
            
            else:
                qs = qs.filter(
                    Q(title__icontains=q) | 
                    Q(isbn__iexact=q)
                )

        return qs.order_by("title")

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
                    {"detail": f"Full Order cancellation and refund cannot be performed at status '{order.status}'."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            payment = getattr(order, "payment", None)

            if (order.status == "paid" or order.status == "shipped") and payment and payment.stripe_payment_intent:
                try:
                    refund = stripe.Refund.create(
                        payment_intent=payment.stripe_payment_intent,
                        reason="requested_by_customer"
                    )

                    order.status = "refunded"
                    payment.status = "refunded"
                    order.total_refunded = order.total
                    payment.set_raw_response = refund
                    payment.save(update_fields=["status", "raw_response", "updated_at"])
                    order.save(update_fields=["status", "updated_at", "total_refunded"])

                    for item in order.items.select_related("book"):
                        items_not_yet_refunded = item.quantity - item.refunded_qty

                        if items_not_yet_refunded > 0:
                            item.book.stock_quantity += items_not_yet_refunded
                            item.refunded_qty = items_not_yet_refunded
                            item.save(update_fields=["refunded_qty"])
                            item.book.save(update_fields=["stock_quantity"])

                    #COMMENTED DURING DEV
                    send_order_cancellation_email(order)
                    serializer = AdminOrderSerializer(order)
                    return Response(
                            {"detail": "Order refunded successfully.",
                             "status": f"{order.status}",
                            "order": serializer.data}, status=status.HTTP_200_OK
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

            serializer = AdminOrderSerializer(order)
            return Response({"detail": "Order cancelled successfully.",
                             "status": f"{order.status}",
                             "order": serializer.data}, status=status.HTTP_200_OK)


class AdminOrderCancelItemsView(APIView):
    permission_classes = [AdminBasePermission]

    def post(self, request, pk):
        # 1. Fetch the order object
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return Response({"detail": "Order not found."}, status=status.HTTP_404_NOT_FOUND)

        # 2. Access the payload (the list of dictionaries)
        # The 'payload' is the second argument you passed, but on the backend,
        # the *entire* request body is the payload. Assuming your service method
        # sends the array as the top-level body:
        refund_items = request.data  # This is the list of items to refund

        if not isinstance(refund_items, list):
            return Response({"detail": "Invalid data format. Expected a list."},
                            status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            ALLOWED_STATUSES = ["shipped", "partially_refunded"]


            if order.status not in ALLOWED_STATUSES:
                return Response(
                    {"detail": f"Partial order refund cannot be performed at status '{order.status}'."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            total_refund_amount = 0

            for item in refund_items:

                item_id = item.get('id')
                refund_qty = item.get('refund_qty')

                if not item_id or not isinstance(refund_qty, int) or refund_qty <= 0:
                    continue

                try:
                    order_item = order.items.select_related('book').get(id=item_id)
                except OrderItem.DoesNotExist:
                    continue

                if (refund_qty + order_item.refunded_qty) > order_item.quantity:
                    return Response({
                        "detail": f"For item {item_id} attempt to refund {refund_qty} + existing {order_item.refunded_qty} already exceeds the ammount of total order ({order_item.quantity})."
                    }, status=status.HTTP_400_BAD_REQUEST)

                order_item.refunded_qty += refund_qty
                order_item.save(update_fields=["refunded_qty"])

                order_item.book.stock_quantity += refund_qty
                order_item.book.save(update_fields=["stock_quantity"])

                total_refund_amount += order_item.unit_price * refund_qty

            payment = getattr(order, "payment", None)

            if payment and payment.stripe_payment_intent and ((total_refund_amount + order.shipping_option.price) <= order.total):

                amount_cents = int((total_refund_amount * Decimal("100")).quantize(Decimal("1")))

                try:
                    refund = stripe.Refund.create(
                        payment_intent=payment.stripe_payment_intent,
                        reason="requested_by_customer",
                        amount=amount_cents
                    )

                    # if (total_refund_amount < order.total):
                    #     order.status = "partially_refunded"
                    #     payment.status = "partially_refunded"
                    # elif (total_refund_amount == order.total):
                    #     order.status = "refunded"
                    #     payment.status = "refunded"

                    order.status = "partially_refunded"
                    payment.status = "partially_refunded"
                    order.total_refunded += total_refund_amount
                    payment.set_raw_response = refund
                    payment.save(update_fields=["status", "raw_response", "updated_at"])
                    order.save(update_fields=["status", "total_refunded", "updated_at"])
                    serializer = AdminOrderSerializer(order)
                    return Response(
                        {"detail": "Items refunded successfully.",
                         "status": f"{order.status}",
                         "order": serializer.data}, status=status.HTTP_200_OK
                    )
                except stripe.errors.StripeError as e:
                    return Response(
                        {"detail": f"Stripe refund failed: {str(e)}"},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                

class AdminUserListView(generics.ListAPIView):
    serializer_class = AdminUserSerializer
    permission_classes = [AdminBasePermission]
    pagination_class = None # Or your specific class

    def get_queryset(self):
        qs = User.objects.all()
        q = self.request.query_params.get("q", "").strip()

        if q:
            if q.lower() == "admins":
                qs = qs.filter(is_superuser=True)
            
            elif q.isdigit():
                qs = qs.filter(Q(id=q) | Q(email__iexact=q))
            
            elif q.lower() == "list_all":
                return qs.prefetch_related('addresses').order_by("-date_joined")
            
            else:
                qs = qs.filter(email__icontains=q)

        return qs.prefetch_related('addresses').order_by("-date_joined")
    

class AdminUserDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = User.objects.all()
    serializer_class = AdminUserSerializer
    permission_classes = [AdminBasePermission]

    def update(self, request, *args, **kwargs):
        target_user = self.get_object()
        acting_user = request.user

        new_is_superuser = request.data.get("is_superuser")

        # Prevent admin from changing their own role
        if (
            target_user.id == acting_user.id
            and "is_superuser" in request.data
            and request.data["is_superuser"] != target_user.is_superuser
        ):
            return Response(
                {"detail": "You cannot change your own admin role."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        
        if new_is_superuser is True and not target_user.is_superuser:
            if not target_user.is_2fa_enabled:
                return Response(
                    {"detail": "User must enable 2FA before being assigned an admin role."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        return super().update(request, *args, **kwargs)
    
    def destroy(self, request, *args, **kwargs):
        target_user = self.get_object()
        acting_user = request.user

        if (target_user.id == acting_user.id) or target_user.is_superuser:
            return Response(
                {"detail": "Cannot delete admin role users."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return super().destroy(request, *args, **kwargs)
    


        
    



