import pytest
from decimal import Decimal
from rest_framework.test import APIClient
from django.urls import reverse
from users.models import User
from catalog.models import Book, Brand, Category, Author

pytestmark = pytest.mark.django_db

# catalog api tests
def setup_catalog_data():
    category = Category.objects.create(name="Fiction")
    brand = Brand.objects.create(name="Penguin")
    author = Author.objects.create(name="Orwell", bio="Writer")
    book = Book.objects.create(
        title="1984",
        description="Dystopian novel",
        price=Decimal("19.84"),
        stock_quantity=10,
        isbn="1234567890",
        weight_g=Decimal("300.00"),
        height_cm=Decimal("20.00"),
        width_cm=Decimal("13.00"),
        depth_cm=Decimal("2.50"),
        category=category,
        brand=brand,
    )
    book.authors.add(author)
    return book, category, brand, author

def test_book_list_and_detail():
    client = APIClient()
    book, _, _, _ = setup_catalog_data()

    resp = client.get("/api/books/")
    assert resp.status_code == 200

    data = resp.json()
    if isinstance(data, dict) and "results" in data:
        results = data["results"]
    else:
        results = data

    # 2. Check the title in the list of dictionaries
    assert any(b["title"] == "1984" for b in results)

    # Detail check
    detail = client.get(f"/api/books/{book.id}/")
    assert detail.status_code == 200
    assert detail.json()["title"] == "1984"


def test_facets_endpoint():
    client = APIClient()
    setup_catalog_data()
    resp = client.get("/api/books/facets/")
    assert resp.status_code == 200
    data = resp.json()
    assert "categories" in data
    assert "brands" in data
    #assert "price_min" in data and "price_max" in data #part of original payload approach (force min and max on frontend according to matches)

def test_suggest_endpoint_with_query():
    client = APIClient()
    setup_catalog_data()
    resp = client.get("/api/books/suggest/?q=1984")
    assert resp.status_code == 200
    suggestions = resp.json()["suggestions"]
    assert "1984" in suggestions

def test_suggest_endpoint_no_query():
    client = APIClient()
    resp = client.get("/api/books/suggest/")
    assert resp.status_code == 200
    assert resp.json()["suggestions"] == []

# User api tests
def create_test_user():
    return User.objects.create_user(
        email="bob@example.com", password="password123"
    )

def test_register_missing_recaptcha(settings):
    settings.RECAPTCHA_SECRET_KEY = "test-secret"
    client = APIClient()
    resp = client.post(
        "/api/users/register/",
        {
            "email": "a@b.com",
            "password": "StrongPass123!",
            "password2": "StrongPass123!",
            "first_name": "A",
            "last_name": "B",
        },
        format="json",
    )
    assert resp.status_code == 400
    assert "recaptcha" in resp.json()
    assert "missing" in str(resp.json()["recaptcha"]).lower()

def test_login_sets_cookie():
    user = create_test_user()
    client = APIClient()
    resp = client.post("/api/users/login/", {"email": user.email, "password": "password123"}, format="json")
    assert resp.status_code == 200
    assert "refresh_token" in resp.cookies

def test_logout_requires_cookie():
    user = create_test_user()
    client = APIClient()
    client.force_authenticate(user=user)
    resp = client.post("/api/users/logout/")
    assert resp.status_code == 400
    assert "error" in resp.json()

def test_password_reset_request_returns_200_even_if_email_invalid():
    client = APIClient()
    resp = client.post("/api/users/password-reset/", {"email": "idontexist@example.com"})
    assert resp.status_code == 200
    assert "detail" in resp.json()

def test_enable_2fa_creates_secret_and_qr():
    user = create_test_user()
    client = APIClient()
    client.force_authenticate(user=user)
    resp = client.post("/api/users/2fa/enable/")
    assert resp.status_code in (200, 201)
    data = resp.json()
    assert "qr_code" in data
    assert data["twofaenabled"] is True
