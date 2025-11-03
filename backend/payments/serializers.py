# payments/serializers.py
from rest_framework import serializers
from .models import Payment

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ["id", "order", "stripe_payment_intent", "payment_method", "amount", "currency", "status", "raw_response", "created_at"]
        read_only_fields = ["id", "stripe_payment_intent", "status", "raw_response", "created_at", "payment_method"]
