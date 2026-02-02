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
    """Return existing cart if one exists (no creation)."""
    user = request.user if request.user.is_authenticated else None
    guest_uuid = request.COOKIES.get("guest_uuid")
    # if guest_uuid:
    #     print("guest uuid: ", guest_uuid)
    # else:
    #     print("no guest uuid")

    if user:
        return Cart.objects.filter(user=user).first()
    elif guest_uuid:
        return Cart.objects.filter(guest_uuid=guest_uuid).first()
    return None

# def get_or_create_cart(request):
#     """Return existing cart or create a new one."""
#     cart = get_cart(request)
#     if cart:
#         return cart
#     user = request.user if request.user.is_authenticated else None
#     if user:
#         cart, _ = Cart.objects.get_or_create(user=user)
#     else:
#         cart = Cart.objects.create(guest_uuid=uuid.uuid4())
#     return cart


# for some reason the version above created weird edge case once that it failed to find cart even when guest_uuid was present
# so this works for double layer protection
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
            guest_uuid = request.COOKIES.get("guest_uuid")
            #print("ADD TO CART UUID: ", guest_uuid)

            # Set cookie if guest and cookie missing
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
            #print("ITEM UPDATE ID ", item.cart.guest_uuid)
        return Response(CartSerializer(item.cart).data)

    def delete(self, request, pk):
        item = get_object_or_404(CartItem, pk=pk)
        cart = item.cart
        item.delete()
        item.cart.save()
        
        return Response(CartSerializer(cart).data, status=status.HTTP_200_OK)
    
class CartSuggestionsView(APIView):
    
    permission_classes = [AllowAny]
    pagination_class = None

    def get(self, request):
        cart = get_cart(request)
        if not cart:
            return Response({"detail": "No active cart"}, status=status.HTTP_404_NOT_FOUND)

        # 1. Get all books in the cart
        cart_book_ids = cart.items.values_list("book_id", flat=True)

        if not cart_book_ids:
            return Response([])

        # 2. Get authors for these books (M2M)
        author_ids = (
            Author.objects
            .filter(books__id__in=cart_book_ids)
            .values_list("id", flat=True)
            .distinct()
        )
        #logger.info("AUTHOR IDS %s", author_ids)

        # 3. Get other books by these authors (exclude cart books)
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

            #logger.info("CATEGORY IDS: %s", category_ids)

            suggestions = (
                Book.objects
                .filter(category_id__in=category_ids)
                .exclude(id__in=cart_book_ids)
                .distinct()
            )
            #logger.info("SUGGESTIONS %s", suggestions)

        # Optional limit
        suggestions = suggestions[:10]

        serializer = BookSuggestionSerializer(suggestions, many=True, context={'request' : request })
        return Response(serializer.data)

    
