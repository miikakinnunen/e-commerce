#carts/views.py
import uuid
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer
from catalog.models import Author, Book, Category
from catalog.serializers import BookListSerializer, BookSuggestionSerializer

import logging

logger = logging.getLogger(__name__)


def get_cart(request):
    user = request.user if request.user.is_authenticated else None
    guest_uuid = request.COOKIES.get("guest_uuid")

    if user:
        return Cart.objects.filter(user=user).first()
    elif guest_uuid:
        return Cart.objects.filter(guest_uuid=guest_uuid).first()
    return None

def get_or_create_cart(request):
    cart = get_cart(request)
    if cart:
        return cart

    user = request.user if request.user.is_authenticated else None

    if user:
        cart, _ = Cart.objects.get_or_create(user=user)
    else:
        guest_uuid = request.COOKIES.get("guest_uuid")
        if guest_uuid:
            cart, _ = Cart.objects.get_or_create(guest_uuid=guest_uuid)
        else:
            cart = Cart.objects.create(guest_uuid=uuid.uuid4())

    return cart




class CartView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        cart = get_cart(request)
        if not cart:
            return Response({"detail": "No active cart"}, status=status.HTTP_404_NOT_FOUND)

        serializer = CartSerializer(cart)
        return Response(serializer.data)



class AddToCartView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        cart = get_or_create_cart(request)
        serializer = CartItemSerializer(data=request.data, context={"cart": cart})
        if serializer.is_valid():
            serializer.save()
            cart.save()
            response = Response(CartSerializer(cart).data, status=status.HTTP_201_CREATED)

            if not request.user.is_authenticated and not request.COOKIES.get("guest_uuid"):
                response.set_cookie(
                    "guest_uuid",
                    str(cart.guest_uuid),
                    max_age=60 * 60 * 24 * 1,
                    samesite="Lax",
                )
            return response
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



class UpdateCartItemView(APIView):
    """
    PATCH -> Change item quantity
    DELETE -> Remove item
    """
    permission_classes = [AllowAny]

    def patch(self, request, pk):
        try:
            item = CartItem.objects.get(pk=pk)
        except CartItem.DoesNotExist:
            error_message = f"Cart does not exist. Check if you have pending payment from an existing order."
            return Response(error_message, status=status.HTTP_404_NOT_FOUND)
        
        quantity = request.data.get("quantity")
        if quantity > item.book.stock_quantity:
            return Response(f"Only {item.book.stock_quantity} copies of {item.book.title} currently in stock.", status=status.HTTP_400_BAD_REQUEST)
        if quantity is not None and int(quantity) > 0:
            item.quantity = int(quantity)
            item.save()
            item.cart.save()

        return Response(CartSerializer(item.cart).data)

    def delete(self, request, pk):
        item = get_object_or_404(CartItem, pk=pk)
        cart = item.cart
        item.delete()
        item.cart.save()
        
        return Response(CartSerializer(cart).data, status=status.HTTP_200_OK)
 
    
class CartSuggestionsView(APIView):
    """
    Shows book suggestions for the user when at cart view based on whats on cart
    Prio: books from the same author > category
    """
    permission_classes = [AllowAny]
    pagination_class = None

    def get(self, request):
        cart = get_cart(request)
        if not cart:
            return Response({"detail": "No active cart"}, status=status.HTTP_404_NOT_FOUND)

        cart_book_ids = cart.items.values_list("book_id", flat=True)

        if not cart_book_ids:
            return Response([])

        author_ids = (
            Author.objects
            .filter(books__id__in=cart_book_ids)
            .values_list("id", flat=True)
            .distinct()
        )

        suggestions = (
            Book.objects
            .filter(authors__id__in=author_ids)
            .exclude(id__in=cart_book_ids)
            .distinct()
        )

        if not suggestions:

            category_ids = (
                Category.objects
                .filter(books__id__in=cart_book_ids)
                .values_list("id", flat=True)
                .distinct()
            )

            suggestions = (
                Book.objects
                .filter(category_id__in=category_ids)
                .exclude(id__in=cart_book_ids)
                .distinct()
            )

        suggestions = suggestions[:10]

        serializer = BookSuggestionSerializer(suggestions, many=True, context={'request' : request })
        return Response(serializer.data)

    
