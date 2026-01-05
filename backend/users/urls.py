# users/urls.py
from django.urls import path
from .views import (
    RegisterView, 
    LogoutView, 
    PasswordResetRequestView, 
    PasswordResetConfirmView,
    Enable2FAView,
    CustomLoginView,
    Verify2FAView,
    GoogleOAuthView,
    CookieTokenRefreshView,
    Disable2FAView,
    UserAddressListCreateView,
    UserAddressDetailView,
    ChangePasswordView,
    )
from rest_framework_simplejwt.views import (
    TokenObtainPairView,   # login → access+refresh
    TokenRefreshView,      # refresh → new access+refresh
    TokenVerifyView,        # optional: verify if token valid
)
urlpatterns = [
    # /api/users/register/
    path('register/', RegisterView.as_view(), name='register'),

    # /api/users/login/
    # -> {access:, refresh:} IF 2FA is off
    # -> {2fa_required:, user_id:} IF 2FA is on
    path("login/", CustomLoginView.as_view(), name="token_obtain_pair"),

    # /api/users/token/refresh/
    path("token/refresh/", CookieTokenRefreshView.as_view(), name="token_refresh"),

    # /api/users/token/verify/
    path("token/verify/", TokenVerifyView.as_view(), name="token_verify"),

    # /api/users/logout/
    path("logout/", LogoutView.as_view(), name="logout"),

    # /api/users/password-reset
    # <- {email:}
    # -> {}
    path("password-reset/", PasswordResetRequestView.as_view(), name="password_reset"),

    # <- {uid:, token:, new_password:, confirm_password}
    path("password-reset/confirm/", PasswordResetConfirmView.as_view(), name="password-reset-confirm"),

    #-> QR code in response
    path("2fa/enable/", Enable2FAView.as_view(), name="enable-2fa"),

    #-> messsage and boolean in response
    path("2fa/disable/", Disable2FAView.as_view(), name="disable-2fa"),

    # <- {user_id:, otp_code}
    # -> {access:, refresh:} (tokens)
    path("2fa/verify/", Verify2FAView.as_view(), name="verify-2fa"),

    path("google-oauth/", GoogleOAuthView.as_view(), name="google_oauth"),

    # GET = list all addresses, POST = create a new address
    path("addresses/", UserAddressListCreateView.as_view(), name="address-list-create"),

    # GET retrieve a single address, PUT/PATCH = update single address, DELETE = delete a single address
    path("addresses/<int:pk>/", UserAddressDetailView.as_view(), name="address-detail"),


    path("change-password/", ChangePasswordView.as_view()),
]