import pytest
from catalog.models import Category, Review, Book, Brand, Author, BookAuthor
from users.models import User, UserAddress



@pytest.fixture
def regular_user(db, django_user_model):
    return django_user_model.objects.create_user(
        email="regular@test.com", password="testpass"
    )

@pytest.fixture
def regular_client(api_client, regular_user):
    api_client.force_authenticate(user=regular_user)
    return api_client

@pytest.fixture
def admin_user(django_user_model):
    return django_user_model.objects.create_superuser(
        email="admin@example.com",
        password="adminpass"
    )

@pytest.fixture
def admin_client(api_client, admin_user):
    api_client.force_authenticate(user=admin_user)
    return api_client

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




@pytest.mark.django_db
def test_contact_support_success(api_client, monkeypatch):
    monkeypatch.setattr("admin.views.send_mail", lambda *args, **kwargs: 1)

    payload = {
        "name": "John Doe",
        "email": "john@example.com",
        "message": "I need help with my order please."
    }

    res = api_client.post("/api/admin/contact/", payload, format="json")

    assert res.status_code == 200
    assert res.json() == {"detail": "Message sent successfully."}


@pytest.mark.django_db
def test_contact_support_missing_fields(api_client):
    payload = {
        "name": "",
        "email": "john@example.com",
        "message": "Hello there"
    }

    res = api_client.post("/api/admin/contact/", payload, format="json")

    assert res.status_code == 400
    assert res.json() == {"detail": "All fields are required."}


@pytest.mark.django_db
def test_contact_support_name_too_long(api_client):
    payload = {
        "name": "A" * 101,
        "email": "john@example.com",
        "message": "This is a valid support message."
    }

    res = api_client.post("/api/admin/contact/", payload, format="json")

    assert res.status_code == 400
    assert res.json() == {"detail": "Name too long."}


@pytest.mark.django_db
def test_contact_support_invalid_email(api_client):
    payload = {
        "name": "John Doe",
        "email": "not-an-email",
        "message": "This is a valid support message."
    }

    res = api_client.post("/api/admin/contact/", payload, format="json")

    assert res.status_code == 400
    assert res.json() == {"detail": "Invalid email address."}


@pytest.mark.django_db
def test_contact_support_message_too_short(api_client):
    payload = {
        "name": "John Doe",
        "email": "john@example.com",
        "message": "Too short"
    }

    res = api_client.post("/api/admin/contact/", payload, format="json")

    assert res.status_code == 400
    assert res.json() == {"detail": "Message too short."}

@pytest.fixture
def admin_user(django_user_model):
    return django_user_model.objects.create_superuser(
        email="admin@example.com",
        password="adminpass"
    )


###BULK UPLOADS
@pytest.mark.django_db
def test_bulk_upload_requires_admin(regular_client):
    res = regular_client.post("/api/admin/bulk-upload/", [], format="json")

    assert res.status_code == 403


@pytest.mark.django_db
def test_bulk_upload_json_success(admin_client):
    payload = [
        {
            "title": "Test Book",
            "description": "A test description",
            "price": "19.99",
            "stock_quantity": 5,
            "isbn": "1234567890",
            "image_url": "",

            "weight_g": "500.00",
            "height_cm": "20.00",
            "width_cm": "13.00",
            "depth_cm": "3.00",

            "category": "Fiction",
            "brand": "Test Brand",
            "authors": ["Author One"],
        }
    ]

    res = admin_client.post(
        "/api/admin/bulk-upload/",
        payload,
        format="json"
    )

    assert res.status_code == 201
    assert res.json()["message"] == "1 books imported successfully"



@pytest.mark.django_db
def test_bulk_upload_json_not_list(admin_client):
    payload = {
        "title": "Invalid payload"
    }

    res = admin_client.post(
        "/api/admin/bulk-upload/",
        payload,
        format="json"
    )

    assert res.status_code == 400
    assert res.json() == {"detail": "Expected a list of books"}


import io
from django.core.files.uploadedfile import SimpleUploadedFile

@pytest.mark.django_db
def test_bulk_upload_csv_success(admin_client):
    csv_content = """title,description,price,stock_quantity,isbn,image_url,weight_g,height_cm,width_cm,depth_cm,category,brand,authors
Test Book,Test desc,19.99,5,1234567890,,500.00,20.00,13.00,3.00,Fiction,Test Brand,Author One
"""

    file = SimpleUploadedFile(
        "books.csv",
        csv_content.encode("utf-8"),
        content_type="text/csv"
    )

    res = admin_client.post(
        "/api/admin/bulk-upload/",
        {"file": file}
    )

    assert res.status_code == 201
    assert res.json()["message"] == "1 books imported successfully"



@pytest.mark.django_db
def test_bulk_upload_serializer_error(admin_client):
    payload = [
        {
            "title": "",
            "authors": [],
        }
    ]

    res = admin_client.post(
        "/api/admin/bulk-upload/",
        payload,
        format="json"
    )

    assert res.status_code == 400


from catalog.views import Category


###CATEGORIES
@pytest.mark.django_db
def test_category_create_requires_admin(regular_client):
    res = regular_client.post(
        "/api/admin/categories/",
        {"name": "Fiction"},
        format="json"
    )

    assert res.status_code == 403

@pytest.mark.django_db
def test_category_create_success(admin_client):
    payload = {
        "name": "Fiction",
        "description": "Books that contain fictional stories"
    }

    res = admin_client.post(
        "/api/admin/categories/",
        payload,
        format="json"
    )

    assert res.status_code == 201
    assert res.json()["name"] == "Fiction"


@pytest.mark.django_db
def test_category_duplicate_name(admin_client):
    Category.objects.create(name="Fiction")

    payload = {
        "name": "Fiction",
        "description": "Duplicate"
    }

    res = admin_client.post(
        "/api/admin/categories/",
        payload,
        format="json"
    )

    assert res.status_code == 400
    assert "name" in res.json()


@pytest.mark.django_db
def test_category_retrieve(admin_client):
    category = Category.objects.create(name="Fiction")

    res = admin_client.get(f"/api/admin/categories/{category.id}/")

    assert res.status_code == 200
    assert res.json()["name"] == "Fiction"


###REVIEWS
@pytest.mark.django_db
def test_admin_review_list_requires_admin(regular_client):
    res = regular_client.get("/api/admin/reviews/")

    assert res.status_code == 403



@pytest.mark.django_db
def test_admin_review_list_only_unapproved(admin_client, book, django_user_model):
    user = django_user_model.objects.create_user(
        email="reviewer@example.com",
        password="pass1234"
    )

    Review.objects.create(
        book=book,
        user=user,
        text_review="Pending review",
        rating=4,
        approved=False
    )

    Review.objects.create(
        book=book,
        user=django_user_model.objects.create_user(
            email="other@example.com",
            password="pass1234"
        ),
        text_review="Approved review",
        rating=5,
        approved=True
    )

    res = admin_client.get("/api/admin/reviews/")

    assert res.status_code == 200
    assert len(res.json()) == 1
    assert res.json()[0]["approved"] is False

@pytest.mark.django_db
def test_admin_can_approve_review(admin_client, review):
    review.approved = False
    review.save()

    res = admin_client.patch(
        f"/api/admin/reviews/{review.id}/",
        {"approved": True},
        format="json"
    )

    assert res.status_code == 200
    review.refresh_from_db()
    assert review.approved is True

@pytest.mark.django_db
def test_admin_cannot_update_already_approved_review(admin_client, review):
    review.approved = True
    review.save()

    res = admin_client.patch(
        f"/api/admin/reviews/{review.id}/",
        {"approved": True},
        format="json"
    )

    assert res.status_code == 400
    assert res.json() == {"detail": "Review already approved."}

###SHIPPING OPTIONS
@pytest.mark.django_db
def test_shipping_option_create_requires_admin(regular_client):
    res = regular_client.post(
        "/api/admin/shipping-options/",
        {
            "name": "Standard",
            "price": "5.99",
            "estimated_days": 3
        },
        format="json"
    )

    assert res.status_code == 403


@pytest.mark.django_db
def test_shipping_option_create_success(admin_client):
    payload = {
        "name": "Standard Shipping",
        "description": "Delivery in 3–5 business days",
        "price": "5.99",
        "estimated_days": 3
    }

    res = admin_client.post(
        "/api/admin/shipping-options/",
        payload,
        format="json"
    )

    assert res.status_code == 201
    assert res.json()["name"] == "Standard Shipping"
    assert res.json()["price"] == "5.99"


@pytest.mark.django_db
def test_shipping_option_missing_price(admin_client):
    payload = {
        "name": "Broken Shipping",
        "estimated_days": 5
    }

    res = admin_client.post(
        "/api/admin/shipping-options/",
        payload,
        format="json"
    )

    assert res.status_code == 400
    assert "price" in res.json()


###AUTHOR AND BRAND RELATED

@pytest.mark.django_db
@pytest.mark.parametrize("url,payload", [
    ("/api/admin/authors/", {"name": "Test Author"}),
    ("/api/admin/brands/", {"name": "Test Brand"}),
])
def test_admin_only_access_for_author_and_brand(api_client, django_user_model, url, payload):
    user = django_user_model.objects.create_user(
        email="user@example.com",
        password="pass1234"
    )
    api_client.force_authenticate(user=user)

    res = api_client.post(url, payload, format="json")

    assert res.status_code == 403

@pytest.mark.django_db
@pytest.mark.parametrize("url,payload,expected_name", [
    ("/api/admin/authors/", {"name": "Jane Austen", "bio": "Writer"}, "Jane Austen"),
    ("/api/admin/brands/", {"name": "Penguin"}, "Penguin"),
])
def test_admin_can_create_author_and_brand(admin_client, url, payload, expected_name):
    res = admin_client.post(url, payload, format="json")

    assert res.status_code == 201
    assert res.json()["name"] == expected_name


@pytest.mark.django_db
def test_brand_name_must_be_unique(admin_client):
    Brand.objects.create(name="Penguin")

    res = admin_client.post(
        "/api/admin/brands/",
        {"name": "Penguin"},
        format="json"
    )

    assert res.status_code == 400
    assert "name" in res.json()


###BOOK RELATED
@pytest.fixture
def book_payload(category, brand=None):
    data = {
        "title": "Payload Book",
        "description": "A test book payload",
        "price": "19.99",
        "stock_quantity": 5,
        "isbn": "9876543210",
        "category": category.id,
        "brand": brand.id if brand else "",
        "weight_g": "500.00",
        "height_cm": "20.00",
        "width_cm": "13.00",
        "depth_cm": "3.00",
        "author_ids": [],
        "new_authors": [],
        "new_brand": "",
    }
    return data


# 1. Non-admin cannot create book
@pytest.mark.django_db
def test_non_admin_cannot_create_book(regular_client, book_payload):
    res = regular_client.post("/api/admin/books/", book_payload)  # multipart-safe
    assert res.status_code == 403  # authenticated but not admin


# 2. Admin can create book with existing category/brand/authors
@pytest.mark.django_db
def test_admin_can_create_book_with_existing_relations(admin_client, category, brand, author, book_payload):
    book_payload.update({
        "brand": brand.id,
        "author_ids": [author.id],
    })
    res = admin_client.post("/api/admin/books/", book_payload)
    assert res.status_code == 201
    assert Book.objects.filter(title="Payload Book").exists()


# 3. Admin can create book with new brand and new authors
@pytest.mark.django_db
def test_admin_can_create_book_with_new_brand_and_authors(admin_client, category, book_payload):
    book_payload.update({
        "brand": "",
        "new_brand": "New Publisher",
        "author_ids": [],
        "new_authors": ["Author One", "Author Two"],
    })
    res = admin_client.post("/api/admin/books/", book_payload)
    assert res.status_code == 201
    assert Book.objects.filter(title="Payload Book").exists()
    assert Brand.objects.filter(name="New Publisher").exists()
    assert Author.objects.filter(name="Author One").exists()
    assert Author.objects.filter(name="Author Two").exists()


# 4. Invalid brand ID returns 400
@pytest.mark.django_db
def test_invalid_brand_id_returns_400(admin_client, category, book_payload):
    book_payload.update({
        "brand": 9999,  # invalid ID
        "author_ids": [],
        "new_brand": "",
    })
    res = admin_client.post("/api/admin/books/", book_payload)
    assert res.status_code == 400
    assert "brand_id" in res.json()


# 5. Admin can update book's authors and brand
@pytest.mark.django_db
def test_admin_can_update_book_authors_and_brand(admin_client, book, brand):
    payload = {
        "brand": brand.id,
        "new_authors": ["Updated Author"],
    }
    res = admin_client.patch(f"/api/admin/books/{book.id}/", payload)
    assert res.status_code == 200
    book.refresh_from_db()
    assert book.brand == brand
    assert book.authors.filter(name="Updated Author").exists()


# 6. Admin can search book by title
@pytest.mark.django_db
def test_admin_book_search_by_title(admin_client, book):
    res = admin_client.get(f"/api/admin/books/?q={book.title}")
    assert res.status_code == 200
    assert any(b["id"] == book.id for b in res.data)