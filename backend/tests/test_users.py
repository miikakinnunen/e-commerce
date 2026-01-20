import pytest
from decimal import Decimal
from unittest.mock import patch

from catalog.models import Book, Brand, Category
from carts.models import Cart, CartItem
from orders.models import Order, OrderItem, ShippingOption
from users.models import UserAddress, User
from payments.models import Payment
import logging
import uuid
from django.urls import reverse
import pyotp
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

@pytest.fixture
def sample_book(db):
    brand = Brand.objects.create(name="Brand")
    category = Category.objects.create(name="Fiction")
    return Book.objects.create(
        title="Book 1",
        isbn="X",
        price=Decimal("10.00"),
        stock_quantity=10,
        weight_g=200, height_cm=20, width_cm=15, depth_cm=3,
        brand=brand, category=category
    )

@pytest.mark.django_db
def test_login_fails_with_wrong_password(api_client, django_user_model):
    user = django_user_model.objects.create_user(
        email="test@example.com",
        password="CorrectPass123!"
    )

    res = api_client.post("/api/users/login/", {
        "email": "test@example.com",
        "password": "WrongPass"
    }, format="json")

    assert res.status_code == 401

@pytest.mark.django_db
def test_login_requires_2fa_when_enabled(api_client, django_user_model):
    user = django_user_model.objects.create_user(
        email="test@example.com",
        password="TestPass123!",
        is_2fa_enabled=True
    )

    res = api_client.post("/api/users/login/", {
        "email": "test@example.com",
        "password": "TestPass123!"
    }, format="json")

    assert res.status_code == 200
    assert res.json()["twofa_required"] is True
    assert res.json()["user_id"] == user.id


@pytest.mark.django_db
def test_login_returns_access_token_when_2fa_disabled(api_client, django_user_model):
    user = django_user_model.objects.create_user(
        email="test@example.com",
        password="TestPass123!"
    )

    res = api_client.post("/api/users/login/", {
        "email": "test@example.com",
        "password": "TestPass123!"
    }, format="json")

    body = res.json()
    assert res.status_code == 200
    assert "access" in body
    assert "user" in body
    assert body["user"]["email"] == user.email


@pytest.mark.django_db
def test_login_sets_refresh_cookie(api_client, django_user_model):
    user = django_user_model.objects.create_user(
        email="test@example.com",
        password="TestPass123!"
    )

    res = api_client.post("/api/users/login/", {
        "email": "test@example.com",
        "password": "TestPass123!"
    }, format="json")

    assert "refresh_token" in res.cookies
    assert res.cookies["refresh_token"]["httponly"] is True


@pytest.mark.django_db
def test_guest_cart_is_merged_on_login(api_client, sample_book, django_user_model):
    # Guest adds item
    res = api_client.post("/api/cart/add/", {
        "book_id": sample_book.id,
        "quantity": 2
    }, format="json")

    guest_uuid = res.cookies["guest_uuid"].value

    # Create user
    user = django_user_model.objects.create_user(
        email="test@example.com",
        password="TestPass123!"
    )

    # Login with guest cookie
    res = api_client.post(
        "/api/users/login/",
        {"email": "test@example.com", "password": "TestPass123!"},
        format="json",
        **{"HTTP_COOKIE": f"guest_uuid={guest_uuid}"}
    )

    cart = Cart.objects.get(user=user)
    assert cart.items.count() == 1
    assert cart.items.first().quantity == 2


@pytest.mark.django_db
def test_login_returns_default_address(api_client, django_user_model):
    user = django_user_model.objects.create_user(
        email="test@example.com",
        password="TestPass123!"
    )

    UserAddress.objects.create(
        user=user,
        address_line1="address_line1",
        city="City",
        postal_code="12345",
        country="FI",
        is_default=True
    )

    res = api_client.post("/api/users/login/", {
        "email": "test@example.com",
        "password": "TestPass123!"
    }, format="json")

    assert res.json()["user"]["default_address"]["city"] == "City"


##Google OAuth

@pytest.mark.django_db
def test_google_oauth_missing_id_token(api_client):
    res = api_client.post("/api/users/google-oauth/", {}, format="json")
    assert res.status_code == 400
    assert res.json()["error"] == "ID token is required"

@pytest.mark.django_db
def test_google_oauth_invalid_token(api_client, monkeypatch):
    from google.oauth2 import id_token

    monkeypatch.setattr(
        id_token,
        "verify_oauth2_token",
        lambda *args, **kwargs: (_ for _ in ()).throw(ValueError())
    )

    res = api_client.post("/api/users/google-oauth/", {
        "id_token": "invalid"
    }, format="json")

    assert res.status_code == 400
    assert res.json()["error"] == "Invalid ID token"


@pytest.mark.django_db
def test_google_oauth_invalid_issuer(api_client, monkeypatch):
    from google.oauth2 import id_token

    monkeypatch.setattr(
        id_token,
        "verify_oauth2_token",
        lambda *args, **kwargs: {
            "iss": "malicious.com",
            "email": "test@example.com",
            "email_verified": True,
        }
    )

    res = api_client.post("/api/users/google-oauth/", {
        "id_token": "fake"
    }, format="json")

    assert res.status_code == 400
    assert res.json()["error"] == "Invalid token issuer"


@pytest.mark.django_db
def test_google_oauth_missing_email(api_client, monkeypatch):
    from google.oauth2 import id_token

    monkeypatch.setattr(
        id_token,
        "verify_oauth2_token",
        lambda *args, **kwargs: {
            "iss": "accounts.google.com",
            "email_verified": True,
        }
    )

    res = api_client.post("/api/users/google-oauth/", {
        "id_token": "fake"
    }, format="json")

    assert res.status_code == 400
    assert "email" in res.json()["error"].lower()


@pytest.mark.django_db
def test_google_oauth_email_not_verified(api_client, monkeypatch):
    from google.oauth2 import id_token

    monkeypatch.setattr(
        id_token,
        "verify_oauth2_token",
        lambda *args, **kwargs: {
            "iss": "accounts.google.com",
            "email": "test@example.com",
            "email_verified": False,
        }
    )

    res = api_client.post("/api/users/google-oauth/", {
        "id_token": "fake"
    }, format="json")

    assert res.status_code == 400
    assert "not verified" in res.json()["error"].lower()


@pytest.mark.django_db
def test_google_oauth_creates_user_without_password(api_client, monkeypatch):
    from google.oauth2 import id_token
    from users.models import User

    monkeypatch.setattr(
        id_token,
        "verify_oauth2_token",
        lambda *args, **kwargs: {
            "iss": "accounts.google.com",
            "email": "newuser@example.com",
            "email_verified": True,
            "given_name": "New",
            "family_name": "User",
        }
    )

    res = api_client.post("/api/users/google-oauth/", {
        "id_token": "valid"
    }, format="json")

    user = User.objects.get(email="newuser@example.com")
    assert not user.has_usable_password()


@pytest.mark.django_db
def test_google_oauth_requires_2fa(api_client, monkeypatch, django_user_model):
    user = django_user_model.objects.create(
        email="test@example.com",
        is_2fa_enabled=True
    )

    from google.oauth2 import id_token
    monkeypatch.setattr(
        id_token,
        "verify_oauth2_token",
        lambda *args, **kwargs: {
            "iss": "accounts.google.com",
            "email": user.email,
            "email_verified": True,
        }
    )

    res = api_client.post("/api/users/google-oauth/", {
        "id_token": "valid"
    }, format="json")

    assert res.status_code == 200
    assert res.json()["twofa_required"] is True


@pytest.mark.django_db
def test_google_oauth_success_returns_tokens(api_client, monkeypatch):
    from google.oauth2 import id_token

    monkeypatch.setattr(
        id_token,
        "verify_oauth2_token",
        lambda *args, **kwargs: {
            "iss": "accounts.google.com",
            "email": "test@example.com",
            "email_verified": True,
        }
    )

    res = api_client.post("/api/users/google-oauth/", {
        "id_token": "valid"
    }, format="json")

    assert res.status_code == 200
    assert "access" in res.json()


@pytest.mark.django_db
def test_google_oauth_sets_refresh_cookie(api_client, monkeypatch):
    from google.oauth2 import id_token

    monkeypatch.setattr(
        id_token,
        "verify_oauth2_token",
        lambda *args, **kwargs: {
            "iss": "accounts.google.com",
            "email": "test@example.com",
            "email_verified": True,
        }
    )

    res = api_client.post("/api/users/google-oauth/", {
        "id_token": "valid"
    }, format="json")

    assert "refresh_token" in res.cookies
    assert res.cookies["refresh_token"]["httponly"] is True


@pytest.mark.django_db
def test_google_oauth_merges_guest_cart(api_client, sample_book, monkeypatch):
    from google.oauth2 import id_token

    # Guest cart
    res = api_client.post("/api/cart/add/", {
        "book_id": sample_book.id,
        "quantity": 1
    }, format="json")

    guest_uuid = res.cookies["guest_uuid"].value

    monkeypatch.setattr(
        id_token,
        "verify_oauth2_token",
        lambda *args, **kwargs: {
            "iss": "accounts.google.com",
            "email": "test@example.com",
            "email_verified": True,
        }
    )

    res = api_client.post(
        "/api/users/google-oauth/",
        {"id_token": "valid"},
        format="json",
        **{"HTTP_COOKIE": f"guest_uuid={guest_uuid}"}
    )

    from carts.models import Cart
    cart = Cart.objects.get(user__email="test@example.com")
    assert cart.items.count() == 1

### LOGOUT

from rest_framework_simplejwt.tokens import RefreshToken


@pytest.mark.django_db
def test_logout_success(regular_client, regular_user):
    refresh = RefreshToken.for_user(regular_user)

    regular_client.cookies["refresh_token"] = str(refresh)

    res = regular_client.post("/api/users/logout/")

    assert res.status_code == 205
    assert res.json()["message"] == "Logout successful"

    assert "refresh_token" in res.cookies
    assert res.cookies["refresh_token"].value == ""


@pytest.mark.django_db
def test_logout_missing_refresh_cookie(regular_client):
    res = regular_client.post("/api/users/logout/")

    assert res.status_code == 400
    assert res.json()["error"] == "Refresh token cookie missing"


@pytest.mark.django_db
def test_logout_invalid_refresh_token(regular_client):
    regular_client.cookies["refresh_token"] = "invalid.token.value"

    res = regular_client.post("/api/users/logout/")

    assert res.status_code == 400
    assert "Invalid or expired token" in res.json()["error"]


@pytest.mark.django_db
def test_logout_requires_auth(api_client):
    res = api_client.post("/api/users/logout/")

    assert res.status_code == 401

### 2FA
@pytest.mark.django_db
class TestEnable2FAView:

    def test_enable_2fa_first_time(self, regular_client, regular_user):
        res = regular_client.post("/api/users/2fa/enable/")
        assert res.status_code == 201

        body = res.json()
        assert body["twofaenabled"] is True
        assert "qr_code" in body

        regular_user.refresh_from_db()
        assert regular_user.is_2fa_enabled is True
        assert regular_user.otp_secret is not None

    def test_enable_2fa_again_returns_existing_qr(self, regular_client, regular_user):
        # Pre-enable 2FA
        regular_user.is_2fa_enabled = True
        regular_user.otp_secret = "TESTSECRET123"
        regular_user.save()

        res = regular_client.post("/api/users/2fa/enable/")
        assert res.status_code == 200

        body = res.json()
        assert body["twofaenabled"] is True
        assert "qr_code" in body
        assert body["message"].lower().startswith("here is your existing")

        regular_user.refresh_from_db()
        # Ensure secret was NOT changed
        assert regular_user.otp_secret == "TESTSECRET123"

    def test_enable_2fa_requires_authentication(self, api_client):
        res = api_client.post("/api/users/2fa/enable/")
        assert res.status_code == 401

@pytest.mark.django_db
class TestDisable2FAView:

    def test_disable_2fa_success(self, regular_client, regular_user):
        regular_user.is_2fa_enabled = True
        regular_user.otp_secret = "SECRET123"
        regular_user.save()

        res = regular_client.post("/api/users/2fa/disable/")
        assert res.status_code == 200

        body = res.json()
        assert body["twofaenabled"] is False

        regular_user.refresh_from_db()
        assert regular_user.is_2fa_enabled is False
        assert regular_user.otp_secret is None

    def test_disable_2fa_when_already_disabled(self, regular_client, regular_user):
        regular_user.is_2fa_enabled = False
        regular_user.otp_secret = None
        regular_user.save()

        res = regular_client.post("/api/users/2fa/disable/")
        assert res.status_code == 400

        body = res.json()
        assert body["twofaenabled"] is False
        assert "already disabled" in body["message"].lower()

    def test_admin_cannot_disable_2fa(self, admin_client, admin_user):
        admin_user.is_2fa_enabled = True
        admin_user.otp_secret = "ADMINSECRET"
        admin_user.save()

        res = admin_client.post("/api/users/2fa/disable/")
        assert res.status_code == 400

        body = res.json()
        assert body["twofaenabled"] is True
        assert "admins cannot turn off" in body["message"].lower()

        admin_user.refresh_from_db()
        assert admin_user.is_2fa_enabled is True

    def test_disable_2fa_requires_authentication(self, api_client):
        res = api_client.post("/api/users/2fa/disable/")
        assert res.status_code == 401


@pytest.mark.django_db
class TestVerify2FAView:

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def user_with_2fa(self):
        secret = pyotp.random_base32()
        user = User.objects.create_user(
            email="2fauser@example.com",
            password="irrelevant",
            is_2fa_enabled=True,
        )
        user.otp_secret = secret
        user.save()
        return user

    def test_verify_2fa_success(self, client, user_with_2fa):
        url = reverse("verify-2fa")

        totp = pyotp.TOTP(user_with_2fa.otp_secret)
        otp_code = totp.now()

        response = client.post(
            url,
            {
                "user_id": user_with_2fa.id,
                "otp_code": otp_code,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        # Access token returned
        assert "access" in response.data

        # User info attached
        user_data = response.data["user"]
        assert user_data["id"] == user_with_2fa.id
        assert user_data["email"] == user_with_2fa.email
        assert user_data["is_2fa_enabled"] is True

        # Refresh token stored in cookie
        assert "refresh_token" in response.cookies
        cookie = response.cookies["refresh_token"]
        assert cookie["httponly"] is True
        assert cookie["secure"] is True
        assert cookie["samesite"] == "Lax"

    def test_verify_2fa_success_with_default_address(self, client, user_with_2fa):
        address = UserAddress.objects.create(
            user=user_with_2fa,
            address_line1="Kotkankallionkatu 6",
            address_line2="C 36",
            city="Kuopio",
            postal_code="70600",
            country="Finland",
            is_default=True,
        )

        totp = pyotp.TOTP(user_with_2fa.otp_secret)
        otp_code = totp.now()

        response = client.post(
            reverse("verify-2fa"),
            {
                "user_id": user_with_2fa.id,
                "otp_code": otp_code,
            },
            format="json",
        )

        assert response.status_code == 200
        assert response.data["user"]["default_address"]["id"] == address.id

    def test_missing_user_id_or_otp_returns_400(self, client):
        response = client.post(
            reverse("verify-2fa"),
            {"otp_code": "123456"},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "error" in response.data

    def test_invalid_user_returns_400(self, client):
        response = client.post(
            reverse("verify-2fa"),
            {
                "user_id": 999999,
                "otp_code": "123456",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["error"] == "Invalid user"

    def test_invalid_otp_returns_400(self, client, user_with_2fa):
        response = client.post(
            reverse("verify-2fa"),
            {
                "user_id": user_with_2fa.id,
                "otp_code": "000000",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["error"] == "Invalid OTP"

        # No refresh cookie on failure
        assert "refresh_token" not in response.cookies



import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        email="user@test.com",
        password="password123"
    )


@pytest.fixture
def other_user(db):
    return User.objects.create_user(
        email="other@test.com",
        password="password123"
    )


@pytest.fixture
def auth_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


@pytest.fixture
def address(user):
    return UserAddress.objects.create(
        user=user,
        address_line1="Kotkankallionkatu 6",
        city="Kuopio",
        postal_code="70600",
        country="Finland",
        is_default=True,
    )


@pytest.mark.django_db
class TestUserAddressListCreateView:

    def test_list_addresses_authenticated(self, auth_client, address):
        res = auth_client.get("/api/users/addresses/")
        assert res.status_code == 200
        assert len(res.json()) == 1
        assert res.json()[0]["address_line1"] == "Kotkankallionkatu 6"

    def test_list_addresses_unauthenticated(self, api_client):
        res = api_client.get("/api/users/addresses/")
        assert res.status_code == 401

    def test_create_address_success(self, auth_client, user):
        data = {
            "address_line1": "Kotkankallionkatu 8",
            "city": "Kuopio",
            "postal_code": "70600",
            "country": "Finland",
            "is_default": False,
            "first_name": "John",
            "last_name": "Doe",
        }

        res = auth_client.post("/api/users/addresses/", data, format="json")
        assert res.status_code == 201

        user.refresh_from_db()
        assert user.first_name == "John"
        assert user.last_name == "Doe"

    def test_create_default_address_unsets_previous(self, auth_client, user, address):
        data = {
            "address_line1": "Kotkankallionkatu 10",
            "city": "Kuopio",
            "postal_code": "70600",
            "country": "Finland",
            "is_default": True,
        }

        res = auth_client.post("/api/users/addresses/", data, format="json")
        assert res.status_code == 201

        address.refresh_from_db()
        assert address.is_default is False
        assert UserAddress.objects.filter(user=user, is_default=True).count() == 1

    def test_create_address_invalid_payload(self, auth_client):
        res = auth_client.post("/api/users/addresses/", {}, format="json")
        assert res.status_code == 400


@pytest.mark.django_db
class TestUserAddressDetailView:

    def test_retrieve_own_address(self, auth_client, address):
        res = auth_client.get(f"/api/users/addresses/{address.id}/")
        assert res.status_code == 200
        assert res.json()["address_line1"] == address.address_line1

    def test_retrieve_other_users_address_fails(self, auth_client, other_user):
        other_address = UserAddress.objects.create(
            user=other_user,
            address_line1="Kotkankallionkatu 6",
            city="Kuopio",
            postal_code="70600",
            country="Finland",
        )

        res = auth_client.get(f"/api/users/addresses/{other_address.id}/")
        assert res.status_code == 404

    def test_update_address_success(self, auth_client, address):
        res = auth_client.patch(
            f"/api/users/addresses/{address.id}/",
            {"address_line1": "Kotkankallionkatu 8",
             "address_line2" : "C 30",
             "city" : "Kuopio",
             "postal_code" : "70600",
             "country" : "Finland",
             "skip_geoapify_check" : True},
            format="json"
        )
        print(res.json())
        assert res.status_code == 200
        address.refresh_from_db()
        assert address.address_line2 == "C 30"
        assert address.address_line1 == "Kotkankallionkatu 8"

    def test_update_sets_default_and_unsets_others(self, auth_client, user):
        addr1 = UserAddress.objects.create(
            user=user, address_line1="Kotkankallionkatu 6", city="Kuopio", postal_code="70600", country="Finland", is_default=True
        )
        addr2 = UserAddress.objects.create(
            user=user, address_line1="Kotkankallionkatu 8", city="Kuopio", postal_code="70600", country="Finland", is_default=False
        )

        res = auth_client.patch(
            f"/api/users/addresses/{addr2.id}/",
            {"address_line1": "Kotkankallionkatu 8",
             "address_line2" : "C 30",
             "city" : "Kuopio",
             "postal_code" : "70600",
             "country" : "Finland",
             "is_default" : True,
             "skip_geoapify_check" : True},
            format="json"
        )
        assert res.status_code == 200

        addr1.refresh_from_db()
        addr2.refresh_from_db()
        assert addr1.is_default is False
        assert addr2.is_default is True
        assert addr2.address_line2 == "C 30"

    def test_update_other_users_address_fails(self, auth_client, other_user):
        other_address = UserAddress.objects.create(
            user=other_user,
            address_line1="Kotkankallionkatu 10",
            city="Kuopio",
            postal_code="70600",
            country="Finland",
        )

        res = auth_client.patch(
            f"/api/users/addresses/{other_address.id}/",
            {"city": "Hack"},
            format="json"
        )
        assert res.status_code == 404

    def test_delete_address(self, auth_client, address):
        res = auth_client.delete(f"/api/users/addresses/{address.id}/")
        assert res.status_code == 204
        assert UserAddress.objects.count() == 0


##PASSWORD RELATED

from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator


@pytest.mark.django_db
class TestChangePasswordView:

    def test_change_password_success(self, regular_client, regular_user):
        payload = {
            "old_password": "testpass",
            "new_password": "NewStrongPass123!",
            "confirm_password": "NewStrongPass123!",
        }

        res = regular_client.post("/api/users/change-password/", payload, format="json")
        assert res.status_code == 200
        assert res.json()["message"] == "Password changed successfully."

        regular_user.refresh_from_db()
        assert regular_user.check_password("NewStrongPass123!")

    def test_change_password_wrong_old_password(self, regular_client):
        payload = {
            "old_password": "WrongTestpass",
            "new_password": "NewStrongPass123!",
            "confirm_password": "NewStrongPass123!",
        }

        res = regular_client.post("/api/users/change-password/", payload, format="json")
        assert res.status_code == 400
        assert res.data["old_password"][0] == "Current password is incorrect."

    def test_change_password_requires_auth(self, api_client):
        payload = {
            "old_password": "testpass",
            "new_password": "NewStrongPass123!",
            "confirm_password": "NewStrongPass123!",
        }

        res = api_client.post("/api/users/change-password/", payload, format="json")
        assert res.status_code == 401

    def test_new_password_and_confirm_password_are_not_same(self, regular_client, regular_user):
        payload = {
            "old_password": "testpass",
            "new_password": "NewStrongPass123!",
            "confirm_password": "WrongStrongPass123!",
        }

        res = regular_client.post("/api/users/change-password/", payload, format="json")
        print(f"\nDEBUG DATA: {res.data}")
        assert res.status_code == 400
        assert res.data["confirm_password"][0] == "New password does not match confirm password."

    def test_new_pass_cannot_be_same_as_old(self, regular_client, regular_user):
        regular_user.set_password("MegaDuperPass123!")
        regular_user.save()
        payload = {
            "old_password": "MegaDuperPass123!",
            "new_password": "MegaDuperPass123!",
            "confirm_password": "MegaDuperPass123!",
        }

        res = regular_client.post("/api/users/change-password/", payload, format="json")
        print(f"\nDEBUG DATA: {res.data}")
        assert res.status_code == 400
        assert res.data["old_password"][0] == "New password must be different from the old password."
from django.core import mail


@pytest.mark.django_db
class TestPasswordResetRequestView:

    def test_password_reset_request_existing_regular_user(self, regular_client, regular_user):
        res = regular_client.post(
            "/api/users/password-reset/",
            {"email": regular_user.email},
            format="json",
        )

        assert res.status_code == 200
        assert len(mail.outbox) == 1
        assert regular_user.email in mail.outbox[0].to

    def test_password_reset_request_non_existing_regular_user(self, regular_client):
        res = regular_client.post(
            "/api/users/password-reset/",
            {"email": "nonexistent@test.com"},
            format="json",
        )

        assert res.status_code == 200
        assert len(mail.outbox) == 0

    def test_password_reset_request_invalid_payload(self, regular_client):
        res = regular_client.post(
            "/api/users/password-reset/",
            {},
            format="json",
        )

        assert res.status_code == 400
        assert "email" in res.json()


@pytest.mark.django_db
class TestPasswordResetConfirmView:

    def test_password_reset_confirm_success(self, regular_client, regular_user):
        uid = urlsafe_base64_encode(force_bytes(regular_user.pk))
        token = default_token_generator.make_token(regular_user)

        payload = {
            "uid": uid,
            "token": token,
            "new_password": "BrandNewPass123!",
            "confirm_password": "BrandNewPass123!",
        }

        res = regular_client.post(
            "/api/users/password-reset/confirm/",
            payload,
            format="json",
        )

        assert res.status_code == 200
        assert "successfully" in res.json()["message"].lower()

        regular_user.refresh_from_db()
        assert regular_user.check_password("BrandNewPass123!")

    def test_password_reset_confirm_invalid_token(self, regular_client, regular_user):
        uid = urlsafe_base64_encode(force_bytes(regular_user.pk))

        payload = {
            "uid": uid,
            "token": "invalid-token",
            "new_password": "BrandNewPass123!",
            "confirm_password": "BrandNewPass123!",
        }

        res = regular_client.post(
            "/api/users/password-reset/confirm/",
            payload,
            format="json",
        )

        assert res.status_code == 400

    def test_password_reset_confirm_invalid_uid(self, regular_client):
        payload = {
            "uid": "invaliduid",
            "token": "invalidtoken",
            "new_password": "BrandNewPass123!",
            "confirm_password": "BrandNewPass123!",
        }

        res = regular_client.post(
            "/api/users/password-reset/confirm/",
            payload,
            format="json",
        )

        assert res.status_code == 400


@pytest.mark.django_db
class TestCookieTokenRefreshView:

    def get_url(self):
        return reverse("token_refresh")

    def test_refresh_with_valid_cookie_returns_access_and_regular_user(
        self,
        regular_client,
        regular_user,
    ):

        refresh = RefreshToken.for_user(regular_user)

        regular_client.cookies["refresh_token"] = str(refresh)

        response = regular_client.post(self.get_url())

        assert response.status_code == status.HTTP_200_OK

        assert "access" in response.data

        assert "refresh" not in response.data

        assert "user" in response.data
        assert response.data["user"]["id"] == regular_user.id
        assert response.data["user"]["email"] == regular_user.email
        assert response.data["user"]["is_2fa_enabled"] == regular_user.is_2fa_enabled

        assert "refresh_token" in response.cookies
        cookie = response.cookies["refresh_token"]

        assert cookie["httponly"] is True
        assert cookie["samesite"] == "Lax"

    def test_refresh_rotates_refresh_token(
        self,
        regular_client,
        regular_user,
    ):
        """
        Refresh token should be single-use:
        - old refresh token becomes invalid
        - new refresh token works
        """
        old_refresh = RefreshToken.for_user(regular_user)
        regular_client.cookies["refresh_token"] = str(old_refresh)

        first_response = regular_client.post(self.get_url())
        assert first_response.status_code == 200

        regular_client.cookies["refresh_token"] = str(old_refresh)
        second_response = regular_client.post(self.get_url())

        assert second_response.status_code in (
            status.HTTP_401_UNAUTHORIZED,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_refresh_missing_cookie_fails(
        self,
        regular_client,
    ):
        """
        Missing refresh cookie:
        - should fail cleanly
        """
        response = regular_client.post(self.get_url())

        assert response.status_code in (
            status.HTTP_401_UNAUTHORIZED,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_refresh_with_invalid_cookie_fails(
        self,
        regular_client,
    ):
        """
        Invalid refresh token in cookie:
        - should not crash
        - should return auth error
        """
        regular_client.cookies["refresh_token"] = "invalid.token.value"

        response = regular_client.post(self.get_url())

        assert response.status_code in (
            status.HTTP_401_UNAUTHORIZED,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_refresh_does_not_require_request_body(
        self,
        regular_client,
        regular_user,
    ):
        """
        Request body should be optional since refresh is read from cookie.
        """
        refresh = RefreshToken.for_user(regular_user)
        regular_client.cookies["refresh_token"] = str(refresh)

        response = regular_client.post(self.get_url(), data={})

        assert response.status_code == 200
        assert "access" in response.data