from django.urls import path
from .views import OrderListCreateView, OrderDetailView, ShippingOptionListView

urlpatterns = [
    path("", OrderListCreateView.as_view(), name="order-list-create"),
    path("<int:pk>/", OrderDetailView.as_view(), name="order-detail"),
    path("shipping-options/", ShippingOptionListView.as_view(), name="shipping-options"),
]
