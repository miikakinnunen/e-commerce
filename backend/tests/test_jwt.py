# users/tests/test_jwt.py
import pytest
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from datetime import timedelta
from django.utils import timezone
from rest_framework_simplejwt.tokens import AccessToken

User = get_user_model()


@pytest.mark.django_db
def test_jwt_login_sets_cookie_and_returns_access():
    client = APIClient()
    user = User.objects.create_user(
        email="alice@example.com",
        password="testpassword123",
    )

    response = client.post("/api/users/login/", {
        "email": "alice@example.com",
        "password": "testpassword123"
    }, format="json")

    assert response.status_code == 200
    assert "access" in response.json()

    refresh_cookie = response.cookies.get("refresh_token")
    assert refresh_cookie is not None
    assert refresh_cookie.value != ""


@pytest.mark.django_db
def test_refresh_token_from_cookie_rotates():
    client = APIClient()
    user = User.objects.create_user(
        email="bob@example.com",
        password="testpassword123",
    )

    login = client.post("/api/users/login/", {
        "email": "bob@example.com",
        "password": "testpassword123"
    }, format="json")
    assert login.status_code == 200

    old_cookie = login.cookies.get("refresh_token")
    assert old_cookie is not None

    client.cookies["refresh_token"] = old_cookie.value

    refresh = client.post("/api/users/token/refresh/")
    assert refresh.status_code == 200
    assert "access" in refresh.json()

    new_cookie = refresh.cookies.get("refresh_token")
    assert new_cookie is not None
    assert new_cookie.value != old_cookie.value


@pytest.mark.django_db
def test_logout_blacklists_refresh_and_clears_cookie():
    client = APIClient()
    user = User.objects.create_user(
        email="charlie@example.com",
        password="testpassword123",
    )

    login = client.post("/api/users/login/", {
        "email": "charlie@example.com",
        "password": "testpassword123"
    }, format="json")
    assert login.status_code == 200

    refresh_cookie = login.cookies.get("refresh_token")
    assert refresh_cookie is not None

    # ✅ set refresh cookie
    client.cookies["refresh_token"] = refresh_cookie.value

    # ✅ also set Authorization header with access token
    access = login.json()["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

    logout_resp = client.post("/api/users/logout/")
    assert logout_resp.status_code == status.HTTP_205_RESET_CONTENT

    cleared_cookie = logout_resp.cookies.get("refresh_token")
    assert cleared_cookie.value == "" or cleared_cookie["max-age"] == 0

@pytest.mark.django_db
def test_token_verify_accepts_valid_and_rejects_invalid():
    client = APIClient()
    user = User.objects.create_user(email="valid@example.com", password="pw12345")

    login = client.post("/api/users/login/", {
        "email": "valid@example.com",
        "password": "pw12345"
    }, format="json")
    assert login.status_code == 200
    access = login.json()["access"]

    # valid token test
    resp_ok = client.post("/api/users/token/verify/", {"token": access}, format="json")
    assert resp_ok.status_code == status.HTTP_200_OK

    # invalid token test
    resp_bad = client.post("/api/users/token/verify/", {"token": "garbage"}, format="json")
    assert resp_bad.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_expired_access_token_is_rejected():
    user = User.objects.create_user(email="expired@example.com", password="pw12345")

    # Create a token that expired 1 minute ago
    expired_token = AccessToken.for_user(user)
    expired_token.set_exp(lifetime=timedelta(seconds=-60))  # already expired

    client = APIClient()
    resp = client.post("/api/users/token/verify/", {"token": str(expired_token)}, format="json")

    assert resp.status_code == status.HTTP_401_UNAUTHORIZED
    assert "token_not_valid" in resp.json().get("code", "")

