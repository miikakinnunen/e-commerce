from django.urls import path
from .views import (
    AdminCategoryListCreateView,
    AdminCategoryDetailView
)

urlpatterns = [
    path("categories/", AdminCategoryListCreateView.as_view(), name="admin-category-list"),
    path("categories/<int:pk>/", AdminCategoryDetailView.as_view(), name="admin-category-detail"),
]
