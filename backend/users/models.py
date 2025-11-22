# users/models.py

from django.db import models
from django.contrib.auth.models import (
    AbstractBaseUser, PermissionsMixin, BaseUserManager
)
from django.utils import timezone
from django.conf import settings

from django_cryptography.fields import encrypt

#0.11
class UserManager(BaseUserManager):
    """
    Custom manager to create users and superusers using email as identifier.
    """

    use_in_migrations = True
    #2.1
    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("The Email field must be set")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    #1
    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        extra_fields.setdefault("is_active", True)
        return self._create_user(email, password, **extra_fields)
    #2
    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")
        return self._create_user(email, password, **extra_fields)

# 0
class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom User model where email is the unique identifier
    and PermissionsMixin provides groups & permissions fields.
    """
    email = models.EmailField('email address', unique=True)
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    # Add 2FA fields
    is_2fa_enabled = models.BooleanField(default=False)
    otp_secret = models.CharField(max_length=32, blank=True, null=True)

    is_staff = models.BooleanField(
        'staff status',
        default=False,
        help_text='Designates whether the user can log into the admin site.'
    )
    is_active = models.BooleanField(
        'active',
        default=True,
        help_text='Designates whether this user should be treated as active.'
    )
    date_joined = models.DateTimeField(default=timezone.now)
    #0.1
    objects = UserManager()

    # email is used to authenticate instead of username
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []  # email is required by USERNAME_FIELD

    def __str__(self):
        return self.email
    
"""
So basically User class will generate SQL insertion like:


CREATE TABLE users_user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,      -- added by Django automatically
    password VARCHAR(128) NOT NULL,            -- from AbstractBaseUser
    last_login DATETIME NULL,                  -- from AbstractBaseUser
    is_superuser BOOLEAN NOT NULL,             -- from PermissionsMixin
    email VARCHAR(254) NOT NULL UNIQUE,        -- our custom field
    first_name VARCHAR(150) NULL,              -- our custom field
    last_name VARCHAR(150) NULL,               -- our custom field
    is_active BOOLEAN NOT NULL DEFAULT 1,      -- our custom field
    is_staff BOOLEAN NOT NULL DEFAULT 0,       -- our custom field
    date_joined DATETIME NOT NULL,             -- our custom field
    -- plus a join table for groups/permissions from PermissionsMixin
);
"""

class UserAddress(models.Model):
    """
    Stores user addresses for shipping/billing.
    Fields are optional so users can prefill gradually.
    Checkout/order validation enforces completeness.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="addresses",
        null=True,
        blank=True,

    )
    # 🔐 PII fields encrypted
    address_line1 = encrypt(models.CharField(max_length=255, blank=True))
    address_line2 = encrypt(models.CharField(max_length=255, blank=True))
    city = encrypt(models.CharField(max_length=100, blank=True))
    postal_code = encrypt(models.CharField(max_length=20, blank=True))
    country = encrypt(models.CharField(max_length=100, blank=True))
    phone_number = encrypt(models.CharField(max_length=30, blank=True))
    is_default = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.address_line1 or '(incomplete)'} - {self.city or 'unknown'}"