from django.urls import path
from .views import OrderListCreateView, OrderDetailView, ShippingOptionListView, OrderCancelView, PendingOrderView

urlpatterns = [
    path("", OrderListCreateView.as_view(), name="order-list-create"),
    path("<int:pk>/", OrderDetailView.as_view(), name="order-detail"),
    path("<int:pk>/cancel/", OrderCancelView.as_view(), name="order-cancel"),
    path("shipping-options/", ShippingOptionListView.as_view(), name="shipping-options"),
    path("pending-order/", PendingOrderView.as_view(), name="pending-order"),
]
