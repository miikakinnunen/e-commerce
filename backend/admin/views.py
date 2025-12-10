from rest_framework import generics, permissions
from catalog.models import Category
from .serializers import AdminCategorySerializer


class AdminCategoryListCreateView(generics.ListCreateAPIView):
    pagination_class = None
    queryset = Category.objects.all().order_by("name")
    serializer_class = AdminCategorySerializer
    permission_classes = [permissions.IsAdminUser]


class AdminCategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    pagination_class = None
    queryset = Category.objects.all()
    serializer_class = AdminCategorySerializer
    permission_classes = [permissions.IsAdminUser]
