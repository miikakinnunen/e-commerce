import pytest
from decimal import Decimal
from rest_framework.test import APIClient
from catalog.models import Book, Brand, Category
from carts.models import Cart, CartItem


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def sample_book(db):
    brand = Brand.objects.create(name="Test Brand")
    category = Category.objects.create(name="Fiction")
    return Book.objects.create(
        title="Book 1",
        isbn="TESTISBN-1",
        price=Decimal("12.50"),
        stock_quantity=10,
        weight_g=200, height_cm=20, width_cm=15, depth_cm=3,
        brand=brand, category=category
    )


# @pytest.mark.django_db
# def test_get_cart_creates_guest_cart(api_client):
#     res = api_client.get("/api/cart/")
#     assert res.status_code == 200
#     assert "guest_uuid" in res.cookies
#     assert "items" in res.json()


@pytest.mark.django_db
def test_add_item_to_cart(api_client, sample_book):
    # Create a cart implicitly by adding
    data = {"book_id": sample_book.id, "quantity": 2}
    res = api_client.post("/api/cart/add/", data, format="json")

    assert res.status_code == 201
    body = res.json()
    assert len(body["items"]) == 1
    assert body["items"][0]["quantity"] == 2
    assert Decimal(body["total"]) == Decimal("25.00")
    assert "guest_uuid" in res.cookies




@pytest.mark.django_db
def test_update_and_remove_cart_item(api_client, sample_book):
    # Add to cart first
    res = api_client.post("/api/cart/add/", {"book_id": sample_book.id, "quantity": 1}, format="json")
    item_id = res.json()["items"][0]["id"]


    # Update quantity
    res = api_client.patch(f"/api/cart/item/{item_id}/", {"quantity": 3}, format="json")
    assert res.status_code == 200
    assert res.json()["items"][0]["quantity"] == 3


    # Remove item
    res = api_client.delete(f"/api/cart/item/{item_id}/")
    assert res.status_code == 200

    # Assert 2: Item Count
    # Assert the cart's overall item count is now 0.
    assert res.json()["item_count"] == 0
    
    # Assert 3: Items List is Empty
    # Assert the nested 'items' list is empty.
    assert len(res.json()["items"]) == 0
    
    # Assert 4: Total Price
    # Assert the total price of the cart is now 0.00.
    assert res.json()["total"] == "0.00"