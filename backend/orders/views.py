from rest_framework import generics, permissions
from .models import Order, ShippingOption
from .serializers import OrderSerializer, ShippingOptionSerializer

class OrderListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = OrderSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return Order.objects.filter(user=user)
        return Order.objects.none()  # guests can’t list all orders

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
    

