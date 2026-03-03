# users/views.py
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from users.serializers import RegisterSerializer, ChangePasswordSerializer, PasswordResetConfirmSerializer, PasswordResetRequestSerializer
from rest_framework_simplejwt.tokens import RefreshToken, TokenError
from rest_framework.views import APIView

# Password reset imports:
from django.urls import reverse
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail  # or EmailMessage
from .serializers import PasswordResetRequestSerializer
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction

# 2FA imports:
import pyotp
from .utils import generate_2fa_qr_code

# CustomLoginView imports:
from rest_framework_simplejwt.views import TokenObtainPairView
from carts.models import Cart

#reCAPTCHA imports:
from .utils import verify_recaptcha

# Google OAuth imports:
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from django.db import IntegrityError, transaction

#For custom refresh token (to accept cookies)
from rest_framework_simplejwt.views import TokenRefreshView
from .serializers import UserSerializer

# For user addresses
from .models import UserAddress
from .serializers import UserAddressSerializer

from rest_framework.permissions import IsAuthenticated

from rest_framework.throttling import AnonRateThrottle

def is_throttling_disabled():
    return getattr(settings, 'DISABLE_THROTTLING', False)

class LoginThrottle(AnonRateThrottle):
    scope = 'login_throttle'
    rate = "5/minute"

    def allow_request(self, request, view):
        if is_throttling_disabled():
            return True
        return super().allow_request(request, view)
    
class LogoutThrottle(AnonRateThrottle):
    scope = 'logout_throttle'
    rate = "3/minute"

    def allow_request(self, request, view):
        if is_throttling_disabled():
            return True
        return super().allow_request(request, view)
    
class OAuthLoginThrottle(AnonRateThrottle):
    scope = 'oauth_login_throttle'
    rate = "5/minute"

    def allow_request(self, request, view):
        if is_throttling_disabled():
            return True
        return super().allow_request(request, view)
    
class RegisterThrottle(AnonRateThrottle):
    scope = 'register_throttle'
    rate = "3/minute"

    def allow_request(self, request, view):
        if is_throttling_disabled():
            return True
        return super().allow_request(request, view)
    



User = get_user_model()


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    throttle_classes = [RegisterThrottle]

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = serializer.save()

        refresh = RefreshToken.for_user(user)
        
        response = Response({
            "access": str(refresh.access_token),
            "user": {
                "id": user.id,
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "is_2fa_enabled": user.is_2fa_enabled,
                "is_superuser": user.is_superuser,
            },
        }, status=status.HTTP_201_CREATED)

        response.set_cookie(
            key="refresh_token",
            value=str(refresh),
            httponly=True,
            secure=True, 
            samesite="Lax",
            max_age=7*24*60*60,
        )
        return response

class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [LogoutThrottle]

    def post(self, request):
        try:
            # get refresh token from a cookie
            refresh_token = request.COOKIES.get("refresh_token")

            if not refresh_token:
                return Response({"error": "Refresh token cookie missing"}, status=status.HTTP_400_BAD_REQUEST)

            # Blacklist the refresh token
            token = RefreshToken(refresh_token)
            token.blacklist()

            # Clear cookie
            response = Response({"message": "Logout successful"}, status=status.HTTP_205_RESET_CONTENT)
            response.delete_cookie("refresh_token")

            return response

        except TokenError:
            return Response({"error": "Invalid or expired token"}, status=status.HTTP_400_BAD_REQUEST)



class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={"request": request},
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {"message": "Password changed successfully."},
            status=status.HTTP_200_OK,
        )

class PasswordResetRequestView(APIView):
    """
    Accepts email, if user exists send a password reset email containing a link with uid+token.
    Returns 200 in all cases to avoid revealing whether the email exists.
    """
    permission_classes = [] 
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True) 
        email = serializer.validated_data["email"]

        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            user = None

        # If user exists, build reset link and send it
        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)

            frontend_base = getattr(settings, "FRONTEND_PASSWORD_RESET_URL", None)
            if frontend_base:
                reset_url = f"{frontend_base}?uid={uid}&token={token}"
            else:
                reset_url = request.build_absolute_uri(
                    reverse("password_reset_confirm") 
                ) + f"?uid={uid}&token={token}"

            # Email subject/text
            subject = "Password reset for your account"
            message = (
                f"Hi,\n\n"
                f"You requested a password reset. Click the link below to reset your password:\n\n"
                f"{reset_url}\n\n"
                f"If you didn't request this, you can safely ignore this email.\n"
            )
            from_email = getattr(settings, "DEFAULT_FROM_EMAIL", None)
            send_mail(subject, message, from_email, [user.email], fail_silently=False)

        return Response({"detail": "If an account with that email exists, a password reset link has been sent."},
                        status=status.HTTP_200_OK)
    

class PasswordResetConfirmView(APIView):
    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Password has been reset successfully"}, status=200)
        return Response(serializer.errors, status=400)
    

######

class Enable2FAView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user

        if user.is_2fa_enabled and user.otp_secret:
            secret = user.otp_secret
            qr_base64 = generate_2fa_qr_code(user.email, secret)
            
            return Response({
                "message": "Here is your existing QR code.",
                "qr_code": qr_base64,
                "twofaenabled": True,
            }, status=status.HTTP_200_OK)
        
        # Generates new secret
        secret = pyotp.random_base32()
        user.otp_secret = secret
        user.is_2fa_enabled = True
        user.save()

        # Generates QR code
        qr_base64 = generate_2fa_qr_code(user.email, secret)

        return Response({
            "message": "Scan QR code with your Authenticator app.",
            "qr_code": qr_base64,
            "twofaenabled": True,
        }, status=status.HTTP_201_CREATED)
    
class Disable2FAView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user

        if user.is_superuser:
            return Response({
                "error": "Admins cannot turn off 2FA",
                "twofaenabled": True,
            }, status=status.HTTP_400_BAD_REQUEST)

        if not user.is_2fa_enabled and not user.otp_secret:
            return Response({
                "error": "2FA is already disabled",
                "twofaenabled": False,
            }, status=status.HTTP_400_BAD_REQUEST)

        user.otp_secret = None
        user.is_2fa_enabled = False
        user.save()

        return Response({
            "message": "2FA login disabled",
            "twofaenabled": False
        }, status=status.HTTP_200_OK)    

class CustomLoginView(TokenObtainPairView): ##
    throttle_classes = [LoginThrottle]
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.user

        if user.is_2fa_enabled:
            return Response({"twofa_required": True, "user_id": user.id}, status=status.HTTP_200_OK)


        refresh = RefreshToken.for_user(user)
        access = refresh.access_token


        default_address = (
            UserAddress.objects
            .filter(user=user, is_default=True)
            .first()
        )

        default_address_data = (
            UserAddressSerializer(default_address).data
            if default_address
            else None
        )
        
        response = Response(
            {
                "access": str(access),
                "user": {
                    "id": user.id,
                    "email": user.email,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "is_2fa_enabled": user.is_2fa_enabled,
                    "is_superuser": user.is_superuser,
                    "default_address": default_address_data,
                },
            },
            status=status.HTTP_200_OK,
        )

        guest_uuid = request.COOKIES.get("guest_uuid")
        if guest_uuid:
            try:
                guest_cart = Cart.objects.get(guest_uuid=guest_uuid)
            except Cart.DoesNotExist:
                guest_cart = None

            if guest_cart:
                # If user already has a cart, decide if you want to merge or override
                existing_user_cart = Cart.objects.filter(user=user).first()

                if existing_user_cart:
                    # Merge guest → user (optional)
                    for item in guest_cart.items.all():
                        existing_item = existing_user_cart.items.filter(book=item.book).first()
                        if existing_item:
                            existing_item.quantity += item.quantity
                            existing_item.save()
                        else:
                            item.cart = existing_user_cart
                            item.save()

                    guest_cart.delete()
                else:
                    # Just attach the guest cart to the user
                    guest_cart.user = user
                    guest_cart.guest_uuid = None
                    guest_cart.save()

                response.delete_cookie("guest_uuid")


        # Set refresh token in HttpOnly cookie
        response.set_cookie(
            key="refresh_token",
            value=str(refresh),
            httponly=True,
            #secure=not settings.DEBUG,  #http value
            secure=True,
            samesite="Lax", 
            #partitioned=True,
            max_age=7*24*60*60, # 7 days
        )

        return response
    

class CookieTokenRefreshView(TokenRefreshView):
    """
    Custom refresh endpoint:
    - Reads refresh token from cookie
    - Rotates refresh token (single-use validation)
    - Stores new refresh token in cookie
    - Returns new access token + user info
    """

    def post(self, request, *args, **kwargs):
        cookie_refresh = request.COOKIES.get("refresh_token")
        if cookie_refresh:
            data = request.data.copy()
            data["refresh"] = cookie_refresh
            request._full_data = data

        response = super().post(request, *args, **kwargs)

        if response.status_code != 200:
            return response

        new_refresh = response.data.pop("refresh", None)
        if new_refresh:
            response.set_cookie(
                key="refresh_token",
                value=new_refresh,
                httponly=True,
                #secure=not settings.DEBUG,  #http value
                secure=True,
                samesite="Lax",
                max_age=7*24*60*60,
            )

        access = response.data.get("access")
        if access:
            try:
                token = RefreshToken(new_refresh) if new_refresh else RefreshToken(cookie_refresh)
                user_id = token["user_id"]
                user = User.objects.get(id=user_id)
                default_address = (
                    UserAddress.objects
                    .filter(user=user, is_default=True)
                    .first()
                )

                default_address_data = (
                    UserAddressSerializer(default_address).data
                    if default_address
                    else None
                )
                response.data["user"] = {
                    "id": user.id,
                    "email": user.email,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "is_2fa_enabled": user.is_2fa_enabled,
                    "is_superuser": user.is_superuser,
                    "default_address": default_address_data,
                }
            except Exception as e:
                print("Error attaching user:", e)

        return response


        

class Verify2FAView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        otp_code = request.data.get("otp_code")
        user_id = request.data.get("user_id")

        if not user_id or not otp_code:
            print("error1")
            return Response({"error": "User ID and OTP code are required"}, status=status.HTTP_400_BAD_REQUEST)

        # ✅ Look up user by ID (only one DB query)
        try:
            user = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            print("error2")
            return Response({"error": "Invalid user"}, status=status.HTTP_400_BAD_REQUEST)

        # Verify OTP
        totp = pyotp.TOTP(user.otp_secret)
        if not totp.verify(otp_code):
            print("error3")
            return Response({"error": "Invalid OTP"}, status=status.HTTP_400_BAD_REQUEST)

        refresh = RefreshToken.for_user(user)
        access = refresh.access_token

        default_address = (
            UserAddress.objects
            .filter(user=user, is_default=True)
            .first()
        )

        default_address_data = (
            UserAddressSerializer(default_address).data
            if default_address
            else None
        )
        
        response = Response(
            {
                "access": str(access),
                "user": {
                    "id": user.id,
                    "email": user.email,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "is_2fa_enabled": user.is_2fa_enabled,
                    "is_superuser": user.is_superuser,
                    "default_address": default_address_data,
                },
            },
            status=status.HTTP_200_OK,
        )

        # 👇 Set refresh token in HttpOnly cookie
        response.set_cookie(
            key="refresh_token",
            value=str(refresh),
            httponly=True,
            #secure=not settings.DEBUG,  #http value
            secure=True,       # only over HTTPS
            samesite="Lax", # protect CSRF
            #partitioned=True,
            max_age=7*24*60*60, # 7 days
        )

        return response

    
####

class GoogleOAuthView(APIView):
    throttle_classes = [OAuthLoginThrottle]
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        id_token_str = request.data.get("id_token")
        if not id_token_str:
            return Response({"error": "ID token is required"}, status=status.HTTP_400_BAD_REQUEST)

        # 1) Verify token with Google's library + ensure audience (your client id)
        try:
            idinfo = id_token.verify_oauth2_token(
                id_token_str,
                google_requests.Request(),
                audience=getattr(settings, "GOOGLE_CLIENT_ID", None),
            )
        except ValueError:
            return Response({"error": "Invalid ID token"}, status=status.HTTP_400_BAD_REQUEST)

        # 2) Basic issuer check
        if idinfo.get("iss") not in ("accounts.google.com", "https://accounts.google.com"):
            return Response({"error": "Invalid token issuer"}, status=status.HTTP_400_BAD_REQUEST)

        # 3) Extract email and verify
        email = idinfo.get("email")
        if not email:
            return Response({"error": "Google token did not provide an email"}, status=status.HTTP_400_BAD_REQUEST)

        # optional but recommended: require provider email_verified
        if not (idinfo.get("email_verified") or idinfo.get("verified_email")):
            return Response({"error": "Google email is not verified"}, status=status.HTTP_400_BAD_REQUEST)

        first_name = idinfo.get("given_name", "")
        last_name = idinfo.get("family_name", "")

        # 4) Get or create user safely (avoid race conditions)
        try:
            with transaction.atomic():
                user, created = User.objects.get_or_create(
                    email=email,
                    defaults={"first_name": first_name, "last_name": last_name},
                )
                if created:
                    # social users typically don't have a local password
                    user.set_unusable_password()
                    user.save()
        except IntegrityError:
            # rare race: another process created user between get_or_create call
            user = User.objects.get(email=email)

        # if 2fa is enabled, prompt for code
        if user.is_2fa_enabled:
                return Response(
                    {"twofa_required": True, "user_id": user.id},
                    status=status.HTTP_200_OK
                )

        # 5) Issue JWTs and set refresh token as HttpOnly cookie
        refresh = RefreshToken.for_user(user)
        access = refresh.access_token
        default_address = (
            UserAddress.objects
            .filter(user=user, is_default=True)
            .first()
        )

        default_address_data = (
            UserAddressSerializer(default_address).data
            if default_address
            else None
        )
        
        resp = Response(
            {
                "access": str(access),
                "user": {
                    "id": user.id,
                    "email": user.email,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "is_2fa_enabled": user.is_2fa_enabled,
                    "is_superuser": user.is_superuser,
                    "default_address": default_address_data,
                },
            },
            status=status.HTTP_200_OK,
        )
        
        guest_uuid = request.COOKIES.get("guest_uuid")
        if guest_uuid:
            try:
                guest_cart = Cart.objects.get(guest_uuid=guest_uuid)
            except Cart.DoesNotExist:
                guest_cart = None

            if guest_cart:
                # if user has existing cart, we merge the two carts
                existing_user_cart = Cart.objects.filter(user=user).first()

                if existing_user_cart: 
                    for item in guest_cart.items.all():
                        existing_item = existing_user_cart.items.filter(book=item.book).first()
                        if existing_item:
                            existing_item.quantity += item.quantity
                            existing_item.save()
                        else:
                            item.cart = existing_user_cart
                            item.save()

                    guest_cart.delete()
                else:
                    guest_cart.user = user
                    guest_cart.guest_uuid = None
                    guest_cart.save()

                resp.delete_cookie("guest_uuid")
                
        resp.set_cookie(
            key="refresh_token",
            value=str(refresh),
            httponly=True,
            secure=True,
            samesite="None" if not settings.DEBUG else "Lax",
            max_age=int(getattr(settings, "SIMPLE_JWT", {}).get("REFRESH_TOKEN_LIFETIME", 7*24*60*60).total_seconds())
            if hasattr(settings, "SIMPLE_JWT") else 7*24*60*60,
        )

        return resp
    



class UserAddressListCreateView(generics.ListCreateAPIView):
    pagination_class = None
    serializer_class = UserAddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserAddress.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        user = self.request.user
        data = self.request.data

        if data.get("is_default"):
            UserAddress.objects.filter(user=user, is_default=True).update(is_default=False)

        address = serializer.save(user=user)

        first_name = data.get("first_name")
        last_name = data.get("last_name")
        updated = False

        if first_name and not user.first_name:
            user.first_name = first_name
            updated = True
        if last_name and not user.last_name:
            user.last_name = last_name
            updated = True

        if updated:
            user.save(update_fields=["first_name", "last_name"])

        return address


class UserAddressDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = UserAddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserAddress.objects.filter(user=self.request.user)

    def perform_update(self, serializer):
        user = self.request.user
        data = self.request.data

        # If updated address is set as default, unset all others first
        if data.get("is_default"):
            UserAddress.objects.filter(user=user, is_default=True).exclude(
                id=serializer.instance.id
            ).update(is_default=False)

        address = serializer.save()

        first_name = data.get("first_name")
        last_name = data.get("last_name")
        updated = False

        if first_name and not user.first_name:
            user.first_name = first_name
            updated = True
        if last_name and not user.last_name:
            user.last_name = last_name
            updated = True

        if updated:
            user.save(update_fields=["first_name", "last_name"])

        return address

