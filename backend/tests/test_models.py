import pytest
from decimal import Decimal
from catalog.models import Book, Category, Brand, Author

@pytest.mark.django_db
def test_create_book_with_all_required_fields():
    category = Category.objects.create(name="Science Fiction")
    brand = Brand.objects.create(name="Penguin")
    author = Author.objects.create(name="Isaac Asimov", bio="Prolific sci-fi writer")

    book = Book.objects.create(
        title="Foundation",
        description="Epic science fiction saga",
        price=Decimal("14.99"),
        stock_quantity=50,
        isbn="9780451524935",
        image_url="http://example.com/foundation.jpg",
        weight_g=Decimal("500.00"),
        height_cm=Decimal("21.00"),
        width_cm=Decimal("14.00"),
        depth_cm=Decimal("3.00"),
        category=category,
        brand=brand,
    )
    book.authors.add(author)

    assert book.title == "Foundation"
    assert book.stock_quantity == 50
    assert book.isbn == "9780451524935"
    assert book.authors.first().name == "Isaac Asimov"
    assert str(book) == "Foundation"

@pytest.mark.django_db
def test_weight_and_dimension_conversions():
    category = Category.objects.create(name="Fantasy")
    brand = Brand.objects.create(name="Tor")
    book = Book.objects.create(
        title="The Hobbit",
        description="Classic fantasy novel",
        price=Decimal("10.50"),
        stock_quantity=100,
        isbn="9780345339683",
        weight_g=Decimal("1000.00"),  # 1 kg
        height_cm=Decimal("20.00"),
        width_cm=Decimal("13.00"),
        depth_cm=Decimal("4.00"),
        category=category,
        brand=brand,
    )

    # Weight conversion: 1000g = ~35.27 oz
    assert book.weight_oz == Decimal("35.27")

    # Dimension conversion
    dims = book.dimensions_in
    assert "in" in dims
    assert "7.87" in dims  # 20 cm ~ 7.87 in

@pytest.mark.django_db
def test_book_requires_dimensions_and_weight():
    category = Category.objects.create(name="Nonfiction")
    brand = Brand.objects.create(name="O’Reilly")

    # Missing required dimension fields should error
    with pytest.raises(Exception):
        Book.objects.create(
            title="Learning Python",
            description="Programming guide",
            price=Decimal("59.99"),
            stock_quantity=5,
            isbn="9781449355739",
            category=category,
            brand=brand,
        )

@pytest.mark.django_db
def test_str_methods_for_related_models():
    c = Category.objects.create(name="Horror")
    b = Brand.objects.create(name="Bloomsbury")
    a = Author.objects.create(name="Stephen King", bio="Master of horror")

    assert str(c) == "Horror"
    assert str(b) == "Bloomsbury"
    assert str(a) == "Stephen King"
