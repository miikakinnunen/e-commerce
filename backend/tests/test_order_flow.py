import pytest
from decimal import Decimal
from unittest.mock import patch
from types import SimpleNamespace

from catalog.models import Book, Brand, Category
from carts.models import Cart, CartItem
from orders.models import Order, OrderItem, ShippingOption
from users.models import UserAddress
from payments.models import Payment
import logging
import uuid

logger = logging.getLogger(__name__)


def mock_payment_intent(*args, **kwargs):
    return SimpleNamespace(
        id="pi_test_mocked",
        client_secret="pi_test_mocked_secret",
        status="requires_payment_method",
    )


@pytest.fixture
def api_client():
    from rest_framework.test import APIClient
    return APIClient()


@pytest.fixture
def sample_book(db):
    brand = Brand.objects.create(name="Brand")
    category = Category.objects.create(name="Fiction")
    return Book.objects.create(
        title="Book 1",
        isbn="X",
        price=Decimal("10.00"),
        stock_quantity=10,
        weight_g=200, height_cm=20, width_cm=15, depth_cm=3,
        brand=brand, category=category
    )


@pytest.fixture
def shipping_option(db):
    return ShippingOption.objects.create(
        name="Standard",
        price=Decimal("5.00"),
        estimated_days=3
    )


@pytest.mark.django_db
def test_checkout_creates_order_and_items(api_client, sample_book, shipping_option, monkeypatch):
    """
    Simulates full checkout:
    - add to cart
    - submit checkout
    - ensure order, items, totals correct
    """
    # 1) Add item to guest cart
    res = api_client.post("/api/cart/add/", {"book_id": sample_book.id, "quantity": 2}, format="json")
    assert res.status_code == 201
    guest_uuid = res.cookies.get("guest_uuid").value

    # 2) Submit checkout
    payload = {
        "email": "test@example.com",
        "first_name": "Test",
        "last_name": "User",
        "shipping_option_id": shipping_option.id,
        "shipping_address": {
            "address_line1": "Kotkankallionkatu 6",
            "address_line2": "C 36",
            "city": "Kuopio",
            "postal_code": "70600",
            "country": "Finland",
            "phone_number": "+358401234567",
        }
    }

    res = api_client.post(
        "/api/orders/",
        payload,
        format="json",
        **{"HTTP_COOKIE": f"guest_uuid={guest_uuid}"}
    )

    assert res.status_code == 201

    order_id = res.json()["id"]
    order = Order.objects.get(pk=order_id)

    # Order total = items (2 × 10.00) = 20.00 + shipping (5.00) = 25.00
    assert order.total == Decimal("25.00")

    items = order.items.all()
    assert items.count() == 1
    assert items[0].quantity == 2
    assert items[0].unit_price == Decimal("10.00")

    # Stock reduced
    sample_book.refresh_from_db()
    assert sample_book.stock_quantity == 8

    # Create Payment Intent
    monkeypatch.setattr("payments.views.stripe.PaymentIntent.create", mock_payment_intent)
    intent = api_client.post(
        "/api/payments/create-intent/",
        {"order_id": order_id},
        format="json"
    )

    assert "payment_intent_id" in intent.json()
    assert "client_secret" in intent.json()



# -------------------------------------------------------------------
#  WEBHOOK TESTS
# -------------------------------------------------------------------

@pytest.mark.django_db
def test_payment_webhook_success_updates_order():
    """
    Tests handle_payment_webhook on payment_intent.succeeded
    without hitting Stripe — payload fully mocked.
    """
    from payments.tasks import handle_payment_webhook

    # Setup test order + payment
    order = Order.objects.create(
        email="a@b.com",
        first_name="A",
        last_name="B",
        total=Decimal("30.00"),
    )
    payment = Payment.objects.create(
        order=order,
        stripe_payment_intent="pi_test_123",
        amount=order.total,
        status="pending"
    )

    payload = {
        "id": "pi_test_123",
        "status": "succeeded",
        "metadata": {"order_id": str(order.id)},
        "charges": {"data": []}
    }

    result = handle_payment_webhook(
        stripe_pi_id="pi_test_123",
        event_type="payment_intent.succeeded",
        payload=payload
    )

    order.refresh_from_db()
    payment.refresh_from_db()

    assert result["status"] == "ok"
    assert payment.status == "succeeded"
    assert order.status == "paid"



@pytest.mark.django_db
def test_registered_user_checkout_flow(api_client, sample_book, shipping_option, monkeypatch, settings):
    """
    Same as guest flow — but the user is registered and authenticated.
    Tests:
    - user registration (mocking recaptcha)
    - login
    - add to user cart
    - submit checkout
    - verify totals, stock, order items
    """

    from payments.tasks import handle_payment_webhook

    # ---------------------------------------------------------
    # 1) CREATE USER (mock recaptcha)
    # ---------------------------------------------------------
    settings.RECAPTCHA_SECRET_KEY = "test-secret"
    monkeypatch.setattr("users.serializers.verify_recaptcha", lambda token: True)
    monkeypatch.setattr("orders.views.stripe.Refund.create", lambda *args, **kwargs: {"id": "mock_refund"})
    monkeypatch.setattr("payments.views.stripe.PaymentIntent.create", mock_payment_intent)


    reg_payload = {
        "email": "user1@example.com",
        "password": "TestPass123!",
        "password2": "TestPass123!",
        "first_name": "John",
        "last_name": "Doe",
        "recaptcha": "dummy",
    }

    res = api_client.post("/api/users/register/", reg_payload, format="json")
    assert res.status_code == 201

    # ---------------------------------------------------------
    # 2) LOGIN USER (session login)
    # ---------------------------------------------------------
    
    login_payload = {
        "email": "user1@example.com",
        "password": "TestPass123!",
    }

    login_res = api_client.post("/api/users/login/", login_payload, format="json")
    assert login_res.status_code == 200

    access = login_res.json()["access"]

    # AUTHENTICATE CLIENT WITH JWT
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    

    # The APIClient now holds session cookies automatically

    # ---------------------------------------------------------
    # 3) Add item to USER cart 
    # ---------------------------------------------------------
    res = api_client.post("/api/cart/add/", {
        "book_id": sample_book.id,
        "quantity": 2
    }, format="json")

    assert res.status_code == 201

    # ---------------------------------------------------------
    # 4) SUBMIT CHECKOUT
    # ---------------------------------------------------------
    payload = {
        "email": "test@example.com",
        "first_name": "Test",
        "last_name": "User",
        "shipping_option_id": shipping_option.id,
        "shipping_address": {
            "address_line1": "Kotkankallionkatu 6",
            "address_line2": "C 36",
            "city": "Kuopio",
            "postal_code": "70600",
            "country": "Finland",
            "phone_number": "+358401234567",
        }
    }

    res = api_client.post("/api/orders/", payload, format="json")
    assert res.status_code == 201

    order_id = res.json()["id"]
    order = Order.objects.get(pk=order_id)

    # ---------------------------------------------------------
    # 5) Validate Order + Items
    # ---------------------------------------------------------
    assert order.total == Decimal("25.00")  # 2×10 + 5 shipping

    items = order.items.all()
    assert items.count() == 1
    assert items[0].quantity == 2
    assert items[0].unit_price == Decimal("10.00")

    # ---------------------------------------------------------
    # 6) Stock should be reduced
    # ---------------------------------------------------------
    sample_book.refresh_from_db()
    assert sample_book.stock_quantity == 8

    # ---------------------------------------------------------
    # 7) Create a payment intent
    # ---------------------------------------------------------
    intent = api_client.post(
        "/api/payments/create-intent/",
        {"order_id": order_id},
        format="json"
    )

    assert intent.status_code == 200
    body = intent.json()
    assert "payment_intent_id" in body
    assert "client_secret" in body

    intent_id = body["payment_intent_id"]
    payment = Payment.objects.get(stripe_payment_intent=intent_id)

    payload = {
        "id": intent_id,
        "status": "succeeded",
        "metadata": {"order_id": str(order_id)},
        "charges": {"data": []}
    }

    result = handle_payment_webhook(
        stripe_pi_id=intent_id,
        event_type="payment_intent.succeeded",
        payload=payload
    )

    order.refresh_from_db()
    payment.refresh_from_db()

    assert result["status"] == "ok"
    assert payment.status == "succeeded"
    assert order.status == "paid"

    # ---------------------------------------------------------
    # 8) Simulate order cancelation
    # ---------------------------------------------------------

    res = api_client.post(f"/api/orders/{order_id}/cancel/", format="json")

    assert res.status_code == 200
    data = res.json()
    assert data["detail"] in ["Order refunded successfully.", "Order cancelled successfully."]

    order.refresh_from_db()
    payment.refresh_from_db()

    assert payment.status == "refunded"
    assert order.status == "refunded"
    sample_book.refresh_from_db()
    assert sample_book.stock_quantity == 10


@pytest.mark.django_db
def test_checkout_fails_with_empty_cart(api_client, shipping_option):
    payload = {
        "email": "test@example.com",
        "first_name": "Test",
        "last_name": "User",
        "shipping_option_id": shipping_option.id,
        "shipping_address": {
            "address_line1": "Kotkankallionkatu 6",
            "address_line2": "C 36",
            "city": "Kuopio",
            "postal_code": "70600",
            "country": "Finland",
            "phone_number": "+358401234567",
        }
    }

    res = api_client.post("/api/orders/", payload, format="json")
    assert res.status_code == 400
    assert "Cart is empty" in str(res.data)


@pytest.mark.django_db
def test_checkout_fails_when_stock_insufficient(api_client, sample_book, shipping_option):
    sample_book.stock_quantity = 2
    sample_book.save()

    res1 = api_client.post("/api/cart/add/", {
        "book_id": sample_book.id,
        "quantity": 2
    }, format="json")

    assert res1.status_code == 201, f"Setup failed: {res1.data}"
    
    sample_book.stock_quantity = 1 
    sample_book.save()

    payload = {
        "email": "test@example.com",
        "first_name": "Test",
        "last_name": "User",
        "shipping_option_id": shipping_option.id,
        "shipping_address": {
            "address_line1": "Kotkankallionkatu 6",
            "address_line2": "C 36",
            "city": "Kuopio",
            "postal_code": "70600",
            "country": "Finland",
            "phone_number": "+358401234567",
        }
    }

    res = api_client.post("/api/orders/", payload, format="json")
    
    assert res.status_code == 400
    assert "Not enough stock" in str(res.data)

@pytest.mark.django_db
def test_checkout_requires_shipping_option(api_client, sample_book):
    api_client.post("/api/cart/add/", {
        "book_id": sample_book.id,
        "quantity": 1
    }, format="json")

    payload = {
        "email": "test@example.com",
        "first_name": "Test",
        "last_name": "User",
        "shipping_address": {
            "address_line1": "Kotkankallionkatu 6",
            "address_line2": "C 36",
            "city": "Kuopio",
            "postal_code": "70600",
            "country": "Finland",
            "phone_number": "+358401234567",
        }
    }

    res = api_client.post("/api/orders/", payload, format="json")
    assert res.status_code == 400
    assert "shipping_option_id" in res.data
    assert res.data["shipping_option_id"][0] == "This field is required."

@pytest.mark.django_db
def test_checkout_fails_with_incomplete_address(api_client, sample_book, shipping_option):
    api_client.post("/api/cart/add/", {
        "book_id": sample_book.id,
        "quantity": 1
    }, format="json")

    payload = {
        "email": "test@example.com",
        "first_name": "Test",
        "last_name": "User",
        "shipping_option_id": shipping_option.id,
        "shipping_address": {
            "address_line1": "Kotkankallionkatu 6",
            "address_line2": "C 36",
            "city": "Kuopio",
            "country": "Finland",
        }
    }

    res = api_client.post("/api/orders/", payload, format="json")
    assert res.status_code == 400
    assert "shipping_address" in res.data


@pytest.mark.django_db
def test_guest_cannot_cancel_paid_order(api_client):

    generated_uuid = str(uuid.uuid4()) 

    order = Order.objects.create(
        status="paid",
        guest_uuid=generated_uuid, 
        total=Decimal("10.00")
    )

    res = api_client.post(
        f"/api/orders/{order.id}/cancel/",
        format="json",
        HTTP_COOKIE=f"guest_uuid={generated_uuid}"
    )

    assert res.status_code == 403


@pytest.mark.django_db
def test_pending_order_returns_404_when_none(api_client):
    res = api_client.get("/api/orders/pending/")
    assert res.status_code == 404
