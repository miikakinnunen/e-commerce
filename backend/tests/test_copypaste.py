import pytest
from catalog.models import Category, Review, Book, Brand
from users.models import User, UserAddress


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
def book(db):
    category = Category.objects.create(name="Test Category")
    brand = Brand.objects.create(name="Test Brand")

    return Book.objects.create(
        title="Test Book",
        price="19.99",
        stock_quantity=5,
        category=category,
        brand=brand,
        weight_g="500.00",
        height_cm="20.00",
        width_cm="13.00",
        depth_cm="3.00",
    )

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
def test_admin_review_list_requires_admin(api_client, django_user_model):
    user = django_user_model.objects.create_user(
        email="user@example.com",
        password="pass1234"
    )
    api_client.force_authenticate(user=user)

    res = api_client.get("/api/admin/reviews/")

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


