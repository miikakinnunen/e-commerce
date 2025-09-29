# tests/test_models.py
import pytest
from django.contrib.auth import get_user_model
from catalog.models import Book, Author, Brand, Category
from decimal import Decimal

User = get_user_model()

pytestmark = pytest.mark.django_db


def test_book_persistence_and_properties():
    author = Author.objects.create(name="George Orwell")
    brand = Brand.objects.create(name="Penguin Classics")
    category = Category.objects.create(name="Dystopian")
    # ...
    book = Book.objects.create(
        title="1984",
        description="Dystopian novel",
        price=Decimal("12.99"),
        weight_g=Decimal("300.00"),
        height_cm=Decimal("20.00"),
        width_cm=Decimal("13.00"),
        depth_cm=Decimal("2.00"),
        brand=brand,
        category=category,
    )
    book.authors.add(author)

    fetched = Book.objects.get(id=book.id)

    assert fetched.title == "1984"
    assert fetched.brand.name == "Penguin Classics"
    assert fetched.category.name == "Dystopian"
    assert author in fetched.authors.all()

    # ✅ Compare as Decimals
    assert fetched.weight_oz == Decimal("10.58")
    assert fetched.dimensions_in == "7.87 x 5.12 x 0.79 in"


def test_user_creation_and_uniqueness():
    # Create user
    user = User.objects.create_user(
        email="test@example.com", password="strongpassword123"
    )
    assert user.email == "test@example.com"
    assert user.check_password("strongpassword123")
    assert user.is_active

    # Email uniqueness should be enforced
    with pytest.raises(Exception):
        User.objects.create_user(
            email="test@example.com", password="anotherpass"
        )
