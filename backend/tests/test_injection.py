import pytest
from rest_framework.test import APIClient
from users.serializers import PasswordResetConfirmSerializer
from unittest.mock import patch

@pytest.mark.django_db
def test_register_input_validation():
    client = APIClient()

    # Malicious email and names
    data = {
        "email": "test'); DROP TABLE users;--@example.com",
        "password": "SafePass123!",
        "password2": "SafePass123!",
        "first_name": "<script>alert('XSS')</script>",
        "last_name": "Doe",
        "recaptcha": "dummy-token",  # skip actual recaptcha verification in tests
    }

        # Patch verify_recaptcha to always return True
    with patch("users.views.verify_recaptcha", return_value=True):
        resp = client.post("/api/users/register/", data, format="json")
    # Should reject malformed email
    assert resp.status_code == 400
    assert "email" in resp.json()

def test_password_reset_confirm_invalid_input():
    # Malformed UID and token
    serializer = PasswordResetConfirmSerializer(data={
        "uid": "invalid-uid",
        "token": "wrongtoken",
        "new_password": "Password123!",
        "confirm_password": "Password123!"
    })

    assert not serializer.is_valid()
    errors = serializer.errors
    assert "Invalid UID" in str(errors) or "token" in str(errors)

@pytest.mark.django_db
def test_book_search_injection():
    client = APIClient()

    # Dangerous search string
    q = "'; DROP TABLE books; --"
    resp = client.get(f"/api/books/suggest/?q={q}")

    # API should handle safely, return empty or normal response
    assert resp.status_code == 200
    assert isinstance(resp.json().get("suggestions"), list)

