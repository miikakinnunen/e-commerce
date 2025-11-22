import pytest

@pytest.fixture
def api_client():
    from rest_framework.test import APIClient
    return APIClient()

@pytest.mark.django_db
def test_user_registration(api_client, monkeypatch):
    # Mock the verify_recaptcha imported inside users.views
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
