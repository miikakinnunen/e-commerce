import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from rest_framework_simplejwt.tokens import RefreshToken


@pytest.mark.django_db
def test_logout_success(regular_client, regular_user):
    refresh = RefreshToken.for_user(regular_user)

    # Attach refresh token as cookie
    regular_client.cookies["refresh_token"] = str(refresh)

    res = regular_client.post("/api/users/logout/")

    assert res.status_code == 205
    assert res.json()["message"] == "Logout successful"

    # Cookie must be cleared
    assert "refresh_token" in res.cookies
    assert res.cookies["refresh_token"].value == ""


@pytest.mark.django_db
def test_logout_missing_refresh_cookie(regular_client):
    res = regular_client.post("/api/users/logout/")

    assert res.status_code == 400
    assert res.json()["error"] == "Refresh token cookie missing"


@pytest.mark.django_db
def test_logout_invalid_refresh_token(regular_client):
    # Invalid token string
    regular_client.cookies["refresh_token"] = "invalid.token.value"

    res = regular_client.post("/api/users/logout/")

    assert res.status_code == 400
    assert "Invalid or expired token" in res.json()["error"]


@pytest.mark.django_db
def test_logout_requires_auth(api_client):
    res = api_client.post("/api/users/logout/")

    assert res.status_code == 401
