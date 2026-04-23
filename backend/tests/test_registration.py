import pytest


@pytest.fixture
def api_client():
    from rest_framework.test import APIClient
    return APIClient()

@pytest.mark.django_db
def test_user_registration(api_client, monkeypatch, settings):
    settings.RECAPTCHA_SECRET_KEY = "test-secret"
    monkeypatch.setattr("users.serializers.verify_recaptcha", lambda token: True)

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
    body = res.json()
    assert "access" in body
    assert "user" in body
    assert body["user"]["email"] == "testuser@example.com"
    assert "refresh_token" in res.cookies


@pytest.mark.django_db
def test_user_registration_missing_recaptcha(api_client, settings):
    settings.RECAPTCHA_SECRET_KEY = "test-secret"
    payload = {
        "email": "testuser@example.com",
        "password": "StrongPass123!",
        "password2": "StrongPass123!",
        "first_name": "Test",
        "last_name": "User",
    }

    res = api_client.post("/api/users/register/", payload, format="json")

    assert res.status_code == 400
    assert "recaptcha" in res.json()
    assert "missing" in str(res.json()["recaptcha"]).lower()


@pytest.mark.django_db
def test_user_registration_invalid_recaptcha(api_client, monkeypatch, settings):
    settings.RECAPTCHA_SECRET_KEY = "test-secret"
    monkeypatch.setattr("users.serializers.verify_recaptcha", lambda token: False)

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
    assert "recaptcha" in res.json()
    assert "failed" in str(res.json()["recaptcha"]).lower()


@pytest.mark.django_db
def test_user_registration_password_mismatch(api_client, monkeypatch, settings):
    settings.RECAPTCHA_SECRET_KEY = "test-secret"
    monkeypatch.setattr("users.serializers.verify_recaptcha", lambda token: True)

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
def test_user_registration_duplicate_email(api_client, monkeypatch, django_user_model, settings):
    settings.RECAPTCHA_SECRET_KEY = "test-secret"
    monkeypatch.setattr("users.serializers.verify_recaptcha", lambda token: True)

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
