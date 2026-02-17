import pytest
from decimal import Decimal
from orders.models import Order, OrderItem, ShippingOption
from payments.models import Payment
from rest_framework.test import APIClient
from catalog.models import Category, Review, Book, Brand, Author, BookAuthor
from users.models import User, UserAddress
from django.contrib.auth import get_user_model

# tests/conftest.py

@pytest.fixture(autouse=True)
def use_dummy_celery_broker(settings):
    settings.CELERY_TASK_ALWAYS_EAGER = True
    settings.CELERY_TASK_EAGER_PROPAGATES = True

@pytest.fixture
def api_client():
    print("\n--- FIXTURE USED ---") 
    return APIClient(secure=True)

@pytest.fixture
def regular_user(db, django_user_model):
    return django_user_model.objects.create_user(
        email="user@test.com", password="testpass", is_2fa_enabled=False, is_superuser=False
    )

@pytest.fixture
def regular_client(api_client, regular_user):
    api_client.force_authenticate(user=regular_user)
    return api_client

@pytest.fixture
def admin_user(django_user_model):
    return django_user_model.objects.create_superuser(
        email="admin@test.com",
        password="adminpass",
        is_2fa_enabled=True,
        is_superuser=True
    )

@pytest.fixture
def admin_client(api_client, admin_user):
    api_client.force_authenticate(user=admin_user)
    return api_client

@pytest.fixture
def superuser_user_no_2fa(db):
    return User.objects.create_user(
        email="staff2fa@test.com",
        password="pass1234",
        is_superuser=False,
        is_2fa_enabled=False,
    )


@pytest.fixture
def user_with_address(db, regular_user):
    UserAddress.objects.create(
        user=regular_user,
        address_line_1="Street 1",
        city="Helsinki",
        postal_code="00100",
        country="FI",
        is_default=True,
    )
    return regular_user

@pytest.fixture
def category(db):
    return Category.objects.create(name="Test Category")

@pytest.fixture
def brand(db):
    return Brand.objects.create(name="Test Brand")

@pytest.fixture
def author(db):
    return Author.objects.create(name="Test Author")

@pytest.fixture
def book(db, category, brand, author):
    book = Book.objects.create(
        title="Test Book",
        description="A book for testing",
        price="19.99",
        stock_quantity=5,
        isbn="1234567890",
        category=category,
        brand=brand,
        weight_g="500.00",
        height_cm="20.00",
        width_cm="13.00",
        depth_cm="3.00",
    )
    book.authors.add(author)
    return book

@pytest.fixture
def review(db, book, django_user_model):
    user = django_user_model.objects.create_user(
        email="reviewer@example.com",
        password="pass1234"
    )

    return Review.objects.create(
        book=book,
        user=user,
        text_review="This is a test review",
        rating=4,
        approved=False,
    )



@pytest.fixture
def shipping_option(db):
    return ShippingOption.objects.create(
        name="Standard",
        price=Decimal("5.00")
    )


@pytest.fixture
def refundable_book(db):
    return Book.objects.create(
        title="Refundable Book",
        price=Decimal("10.00"),
        stock_quantity=10,
        isbn="1112223334",
        weight_g="500",
        height_cm="20",
        width_cm="13",
        depth_cm="3",
    )


@pytest.fixture
def order(db, admin_user, shipping_option):
    return Order.objects.create(
        user=admin_user,
        email="test@test.com",
        first_name="Test",
        last_name="User",
        status="paid",
        shipping_option=shipping_option,
        total=Decimal("25.00"),
    )


@pytest.fixture
def order_item(db, order, refundable_book):
    return OrderItem.objects.create(
        order=order,
        book=refundable_book,
        quantity=2,
        unit_price=Decimal("10.00"),
    )


@pytest.fixture
def payment(db, order):
    return Payment.objects.create(
        order=order,
        status="paid",
        stripe_payment_intent="pi_test_123",
        amount=Decimal("2500")
    )

