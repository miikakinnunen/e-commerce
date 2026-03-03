from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode

#reCAPTCHA imports:
from .utils import verify_recaptcha

from .models import UserAddress

from django.conf import settings
import requests
GEOAPIFY_API_KEY = getattr(settings, "GEOAPIFY_API_KEY", None)

import logging
logger = logging.getLogger(__name__)

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)
    password2 = serializers.CharField(write_only=True, required=True)
    recaptcha = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = ('email', 'first_name', 'last_name', 'password', 'password2', 'recaptcha')

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Passwords do not match."})

        recaptcha_secret = getattr(settings, 'RECAPTCHA_SECRET_KEY', None)
        if recaptcha_secret:
            token = attrs.get('recaptcha')
            if not token:
                raise serializers.ValidationError({"recaptcha": "reCAPTCHA token is missing."})
            
            if not verify_recaptcha(token):
                raise serializers.ValidationError({"recaptcha": "reCAPTCHA verification failed."})
        
        return attrs

    def create(self, validated_data):
        # Remove the fields that don't belong to the User model
        validated_data.pop('password2')
        validated_data.pop('recaptcha', None) 
        
        return User.objects.create_user(**validated_data)


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True, required=True)
    new_password = serializers.CharField(write_only=True, required=True)
    confirm_password = serializers.CharField(write_only=True, required=True)

    def validate_old_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value

    def validate_new_password(self, value):
        user = self.context["request"].user
        validate_password(value, user)

        return value

    def validate(self, attrs):
        if attrs["old_password"] == attrs["new_password"]:
            raise serializers.ValidationError(
                {"old_password": "New password must be different from the old password."}
            )
        
        if attrs["confirm_password"] != attrs["new_password"]:
            raise serializers.ValidationError(
                {"confirm_password": "New password does not match confirm password."}
            )
            
        return attrs
    
        

    def save(self, **kwargs):
        user = self.context["request"].user
        user.set_password(self.validated_data["new_password"])
        user.save(update_fields=["password"])
        return user

class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        uid = attrs.get("uid")
        token = attrs.get("token")
        new_password = attrs.get("new_password")
        confirm_password = attrs.get("confirm_password")

        if new_password != confirm_password:
            raise serializers.ValidationError("Passwords do not match")

        # Decode uid → get user
        try:
            uid = force_str(urlsafe_base64_decode(uid))
            user = User.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            raise serializers.ValidationError("Invalid UID")

        # Check token validity of token (which was specifically created for this user) against the actual user
        if not default_token_generator.check_token(user, token):
            raise serializers.ValidationError("Invalid or expired token")

        attrs["user"] = user
        return attrs

    def save(self, **kwargs):
        user = self.validated_data["user"]
        new_password = self.validated_data["new_password"]
        user.set_password(new_password)
        user.save()
        return user
    
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name")




class UserAddressSerializer(serializers.ModelSerializer):

    skip_geoapify_check = serializers.BooleanField(write_only=True, required=False)

    class Meta:
        model = UserAddress
        fields = "__all__"
        read_only_fields = ["user"]

    def create(self, validated_data):
        request = self.context.get("request")
        if request and hasattr(request, "user"):
            validated_data["user"] = request.user
        return super().create(validated_data)
    
    def validate(self, data):
      
        skip_check = data.pop("skip_geoapify_check", False)


        if skip_check:         
            for field in ["address_line1", "city", "postal_code", "country"]:
                if not data.get(field):
                    raise serializers.ValidationError({field: f"{field.replace('_',' ').title()} is required."})
            
            return data

        if not GEOAPIFY_API_KEY:
            return data

        query = f"{data.get('address_line1')}, {data.get('city')}, {data.get('postal_code')}, {data.get('country')}"
        url = (
            "https://api.geoapify.com/v1/geocode/search"
            f"?text={requests.utils.quote(query)}&limit=1&apiKey={GEOAPIFY_API_KEY}"
        )

        try:
            res = requests.get(url, timeout=5)
            res.raise_for_status()
            result = res.json()
            features = result.get("features", [])
            if not features:
                raise serializers.ValidationError("Could not find this address on Geoapify.")

            feature = features[0]
            props = feature.get("properties", {})

            result_type = props.get("result_type")

            if result_type not in ("building", "address", "postcode", "street"):
                raise serializers.ValidationError(
                    f"Address validation failed: result type '{result_type}' is not a known building or precise address."
                )

            

            # --- CONFIDENCE CHECK ---
            confidence = 1.0
            rank = props.get("rank") or {}
            if isinstance(rank, dict) and rank.get("confidence") is not None:
                 confidence = float(rank["confidence"])
            
            CONFIDENCE_THRESHOLD = 0.7 
            if confidence < CONFIDENCE_THRESHOLD:
                raise serializers.ValidationError(f"Address confidence is too low ({confidence:.2f}), please check your address details.")

            # --- STRICTNESS CHECK: Require a house/street match ---
            # If Geoapify returns a country or city center, it's not a precise address.
            if not props.get("street") or not props.get("housenumber"):
                 raise serializers.ValidationError("Address must include a street and building number.")

            # Normalize strings for comparison
            def norm(x): return (x or "").strip().lower()

            match_city = norm(props.get("city"))
            match_postcode = norm(str(props.get("postcode") or ""))
            match_country = norm(props.get("country"))

            input_city = norm(data["city"])
            input_postcode = norm(str(data["postal_code"]))
            input_country = norm(data["country"])

            if not match_city or not match_postcode:
                raise serializers.ValidationError("Geoapify could not determine a city/postcode for this address.")

            if match_city != input_city or match_postcode != input_postcode:
                raise serializers.ValidationError(
                    f"Provided city/postcode ({input_city} {input_postcode}) does not match validated location ({match_city} {match_postcode})."
                )

            if match_city and match_city != input_city:
                raise serializers.ValidationError("Provided city does not match validated location.")

            if match_postcode and match_postcode != input_postcode:
                raise serializers.ValidationError("Postal code does not match the provided city.")

            if match_country and match_country != input_country:
                raise serializers.ValidationError("Country does not match validated location.")

        except requests.exceptions.RequestException:
            raise serializers.ValidationError("Failed to connect to Geoapify API.")
        except ValueError:
            raise serializers.ValidationError("Invalid Geoapify API response.")

        return data

