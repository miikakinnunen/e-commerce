import pytest
from decimal import Decimal
from catalog.models import Book, Brand, Category
from carts.models import Cart, CartItem

@pytest.mark.django_db
def test_cart_total_and_item_count():
    # Setup catalog data
    brand = Brand.objects.create(name="Test Brand")
    category = Category.objects.create(name="Fiction")
    book1 = Book.objects.create(
        title="Book 1", price=Decimal("10.00"), stock_quantity=10,
        isbn="TESTISBN-1",
        weight_g=100, height_cm=10, width_cm=10, depth_cm=2,
        brand=brand, category=category
    )
    book2 = Book.objects.create(
        title="Book 2", price=Decimal("15.00"), stock_quantity=5, isbn="TESTISBN-2",
        weight_g=120, height_cm=10, width_cm=10, depth_cm=2,
        brand=brand, category=category
    )

    # Create a cart and add items
    cart = Cart.objects.create()
    CartItem.objects.create(cart=cart, book=book1, quantity=2, unit_price=book1.price)
    CartItem.objects.create(cart=cart, book=book2, quantity=1, unit_price=book2.price)

    # Check totals
    assert cart.item_count() == 3
    assert cart.total == Decimal("35.00")
