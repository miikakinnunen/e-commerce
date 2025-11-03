# payments/urls.py
from django.urls import path
from .views import CreatePaymentIntentView, StripeWebhookView

urlpatterns = [
    path("create-intent/", CreatePaymentIntentView.as_view(), name="payments-create-intent"),
    path("webhook/", StripeWebhookView.as_view(), name="stripe-webhook"),
]
