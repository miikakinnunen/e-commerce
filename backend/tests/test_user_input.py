import pytest
from users.serializers import RegisterSerializer, PasswordResetConfirmSerializer
from django.contrib.auth import get_user_model
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from unittest.mock import patch

User = get_user_model()

@pytest.mark.django_db
def test_register_serializer_password_mismatch():
    data = {
        "email": "test@example.com",
        "password": "secret123",
        "password2": "secret321",  # mismatch
        "first_name": "Test",
        "last_name": "User"
    }
    serializer = RegisterSerializer(data=data)
    assert not serializer.is_valid()
    assert "password" in serializer.errors

@pytest.mark.django_db
def test_register_serializer_success():
    data = {
        "email": "test2@example.com",
        "password": "salasana123",
        "password2": "salasana123",
        "first_name": "Test",
        "last_name": "User",
        "recaptcha": "dummy-token",
    }
    with patch("users.serializers.verify_recaptcha", return_value=True):
        serializer = RegisterSerializer(data=data)
    assert serializer.is_valid(), serializer.errors
    user = serializer.save()
    assert user.email == "test2@example.com"
    assert user.check_password("salasana123")

@pytest.mark.django_db
def test_password_reset_confirm_serializer_invalid_uid():
    user = User.objects.create_user(email="reset@example.com", password="salasana123")
    uid = "invaliduid"
    token = default_token_generator.make_token(user)
    data = {
        "uid": uid,
        "token": token,
        "new_password": "newpass123",
        "confirm_password": "newpass123"
    }
    serializer = PasswordResetConfirmSerializer(data=data)
    assert not serializer.is_valid()
    assert "non_field_errors" in serializer.errors or "Invalid UID" in str(serializer.errors)

@pytest.mark.django_db
def test_password_reset_confirm_serializer_password_mismatch():
    user = User.objects.create_user(email="reset2@example.com", password="salasana123")
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    data = {
        "uid": uid,
        "token": token,
        "new_password": "newpass123",
        "confirm_password": "wrongpass"
    }
    serializer = PasswordResetConfirmSerializer(data=data)
    assert not serializer.is_valid()
    assert "Passwords do not match" in str(serializer.errors)

@pytest.mark.django_db
def test_password_reset_confirm_serializer_success():
    user = User.objects.create_user(email="reset3@example.com", password="salasana123")
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    data = {
        "uid": uid,
        "token": token,
        "new_password": "newpass123",
        "confirm_password": "newpass123"
    }
    serializer = PasswordResetConfirmSerializer(data=data)
    assert serializer.is_valid(), serializer.errors
    serializer.save()
    user.refresh_from_db()
    assert user.check_password("newpass123")
