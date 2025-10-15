#carts/views.py
import uuid
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer


def get_or_create_cart(request):
    """
    Helper function to get or create a cart for either:
    - authenticated user
    - guest using cookie UUID
    """
    user = request.user if request.user.is_authenticated else None
    guest_uuid = request.COOKIES.get("guest_uuid")

    if user:
        cart, _ = Cart.objects.get_or_create(user=user)
    else:
        if guest_uuid:
            cart, _ = Cart.objects.get_or_create(guest_uuid=guest_uuid)
        else:
            cart = Cart.objects.create(guest_uuid=uuid.uuid4())
    return cart


class CartView(APIView):
    """
    GET -> Retrieve or create cart
    """
    permission_classes = [AllowAny]

    def get(self, request):
        cart = get_or_create_cart(request)
        serializer = CartSerializer(cart)
        response = Response(serializer.data)

        # If guest, ensure cookie exists
        if not request.user.is_authenticated and not request.COOKIES.get("guest_uuid"):
            response.set_cookie("guest_uuid", str(cart.guest_uuid), max_age=60 * 60 * 24 * 30)  # 30 days
        return response


class AddToCartView(APIView):
    """
    POST -> Add book to cart.
    Payload: {"book_id": <id>, "quantity": 1}
    """
    permission_classes = [AllowAny]

    def post(self, request):
        cart = get_or_create_cart(request)
        serializer = CartItemSerializer(
            data=request.data,
            context={"cart": cart}
        )
        if serializer.is_valid():
            serializer.save()
            return Response(
                CartSerializer(cart).data, status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateCartItemView(APIView):
    """
    PATCH -> Change item quantity
    DELETE -> Remove item
    """
    permission_classes = [AllowAny]

    def patch(self, request, pk):
        item = get_object_or_404(CartItem, pk=pk)
        quantity = request.data.get("quantity")
        if quantity is not None and int(quantity) > 0:
            item.quantity = int(quantity)
            item.save()
        return Response(CartSerializer(item.cart).data)

    def delete(self, request, pk):
        item = get_object_or_404(CartItem, pk=pk)
        cart = item.cart
        item.delete()
        return Response(CartSerializer(cart).data, status=status.HTTP_200_OK)
