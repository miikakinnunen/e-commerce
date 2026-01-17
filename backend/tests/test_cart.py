import pytest
from decimal import Decimal
from catalog.models import Book, Brand, Category, Author, BookAuthor
from carts.models import Cart, CartItem
from rest_framework.test import APIClient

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

@pytest.mark.django_db
def test_get_cart_without_existing_cart_returns_404(api_client):
    res = api_client.get("/api/cart/")
    assert res.status_code == 404
    assert res.json()["detail"] == "No active cart"


@pytest.mark.django_db
def test_add_item_exceeding_stock_returns_400(api_client, book):
    res = api_client.post(
        "/api/cart/add/",
        {"book_id": book.id, "quantity": 999},
        format="json",
    )

    assert res.status_code == 400
    assert "not enough stock" in str(res.json()).lower()


@pytest.mark.django_db
def test_update_cart_item_exceeding_stock(api_client, book):
    res = api_client.post("/api/cart/add/", {"book_id": book.id, "quantity": 1}, format="json")
    item_id = res.json()["items"][0]["id"]

    res = api_client.patch(
        f"/api/cart/item/{item_id}/",
        {"quantity": 999},
        format="json",
    )

    assert res.status_code == 400


@pytest.mark.django_db
def test_update_nonexistent_cart_item_returns_404(api_client):
    res = api_client.patch("/api/cart/item/9999/", {"quantity": 1}, format="json")
    assert res.status_code == 404

@pytest.mark.django_db
def test_delete_nonexistent_cart_item_returns_404(api_client):
    res = api_client.delete("/api/cart/item/9999/")
    assert res.status_code == 404

@pytest.mark.django_db
def test_guest_cart_reused_with_cookie_and_empty_cart_returns_empty_suggestion_list(api_client, book):
    res1 = api_client.post("/api/cart/add/", {"book_id": book.id, "quantity": 1}, format="json")
    # guest_uuid = res1.cookies["guest_uuid"].value
    assert "guest_uuid" in res1.data
    # api_client.cookies["guest_uuid"] = guest_uuid
    res2 = api_client.post("/api/cart/add/", {"book_id": book.id, "quantity": 1}, format="json")

    assert len(res2.json()["items"]) == 1
    assert res2.json()["items"][0]["quantity"] == 2

    api_client.delete(f"/api/cart/add/{book.id}")

    res3 = api_client.get("/api/cart/suggestions/")
    assert res3.status_code == 200
    assert res3.json() == []


@pytest.mark.django_db
def test_cart_suggestions_without_cart_returns_404(api_client):
    res = api_client.get("/api/cart/suggestions/")
    assert res.status_code == 404




@pytest.mark.django_db
def test_cart_suggestions_by_author(api_client):
    brand = Brand.objects.create(name="Brand")
    category = Category.objects.create(name="Cat")

    author = Author.objects.create(name="Author A")

    book_in_cart = Book.objects.create(
        title="Cart Book", price=10, stock_quantity=5,
        isbn="CART1",
        weight_g=1, height_cm=1, width_cm=1, depth_cm=1,
        brand=brand, category=category,
    )
    book_in_cart.authors.add(author)

    suggested = Book.objects.create(
        title="Suggested Book", price=12, stock_quantity=5,
        isbn="SUGG1",
        weight_g=1, height_cm=1, width_cm=1, depth_cm=1,
        brand=brand, category=category,
    )
    suggested.authors.add(author)

    api_client.post("/api/cart/add/", {"book_id": book_in_cart.id, "quantity": 1}, format="json")
    res = api_client.get("/api/cart/suggestions/")

    assert res.status_code == 200
    assert len(res.json()) == 1
    assert res.json()[0]["id"] == suggested.id
