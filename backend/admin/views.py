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


