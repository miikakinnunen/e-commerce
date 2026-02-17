import pytest


@pytest.fixture
def api_client():
    from rest_framework.test import APIClient
    return APIClient()

@pytest.mark.django_db
def test_user_registration(api_client, monkeypatch):
    # Mocking the verify_recaptcha imported inside users.views
    monkeypatch.setattr(
        "users.views.verify_recaptcha",
        lambda token: True
    )

    payload = {
        "email": "testuser@example.com",
        "password": "StrongPass123!",
        "password2": "StrongPass123!",
        "first_name": "Test",
        "last_name": "User",
        "recaptcha": "dummy_token"
    }

    res = api_client.post("/api/users/register/", payload, format="json")

    assert res.status_code == 201
    assert res.json() == {"message": "User created successfully"}


@pytest.mark.django_db
def test_user_registration_missing_recaptcha(api_client):
    payload = {
        "email": "testuser@example.com",
        "password": "StrongPass123!",
        "password2": "StrongPass123!",
        "first_name": "Test",
        "last_name": "User",
    }

    res = api_client.post("/api/users/register/", payload, format="json")

    assert res.status_code == 400
    assert res.json() == {"error": "reCAPTCHA is required"}


@pytest.mark.django_db
def test_user_registration_invalid_recaptcha(api_client, monkeypatch):
    monkeypatch.setattr(
        "users.views.verify_recaptcha",
        lambda token: False
    )

    payload = {
        "email": "testuser@example.com",
        "password": "StrongPass123!",
        "password2": "StrongPass123!",
        "first_name": "Test",
        "last_name": "User",
        "recaptcha": "bad_token"
    }

    res = api_client.post("/api/users/register/", payload, format="json")

    assert res.status_code == 400
    assert res.json() == {"error": "Invalid reCAPTCHA"}


@pytest.mark.django_db
def test_user_registration_password_mismatch(api_client, monkeypatch):
    monkeypatch.setattr(
        "users.views.verify_recaptcha",
        lambda token: True
    )

    payload = {
        "email": "testuser@example.com",
        "password": "StrongPass123!",
        "password2": "WrongPass123!",
        "first_name": "Test",
        "last_name": "User",
        "recaptcha": "dummy_token"
    }

    res = api_client.post("/api/users/register/", payload, format="json")

    assert res.status_code == 400
    assert "password" in res.json() or "non_field_errors" in res.json()


@pytest.mark.django_db
def test_user_registration_duplicate_email(api_client, monkeypatch, django_user_model):
    monkeypatch.setattr(
        "users.views.verify_recaptcha",
        lambda token: True
    )

    django_user_model.objects.create_user(
        email="testuser@example.com",
        password="StrongPass123!"
    )

    payload = {
        "email": "testuser@example.com",
        "password": "StrongPass123!",
        "password2": "StrongPass123!",
        "first_name": "Test",
        "last_name": "User",
        "recaptcha": "dummy_token"
    }

    res = api_client.post("/api/users/register/", payload, format="json")

    assert res.status_code == 400
    assert "email" in res.json()

