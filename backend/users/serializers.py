from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

## `PasswordResetConfirmSerializer` imports (explained at 0.43)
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



"""
Imports:

1. from rest_framework import serializers
    * This imports DRFs serializer tools.
    * We will use ModelSerializer to automatically map our User model to JSON fields.
    * Example: serializers.CharField() defines a text field, serializers.EmailField() defines an email.

2. from django.contrib.auth import get_user_model
    * Since we are using a custom User model (instead of Djangos default one), get_user_model() is the safe way to always grab the correct model.
    * That way our code wont break if we customize further.

from django.contrib.auth.password_validation import validate_password
    * Django has built-in password validation (minimum length, not too common, etc).
    * Instead of writing our own rules, we reuse Djangos validators here.
"""
#Stores our User model (your users.User) in a variable for easier reference.
User = get_user_model()


"""
    * We define a serializer called RegisterSerializer.
    * It extends ModelSerializer which automatically knows how to map our model fields.
    *This serializer will be used when a new user registers.

    Raw Input Data (data dict)
        ↓
    serializer = RegisterSerializer(data=data)
            ↓
    .is_valid() → built-in validation
            ↓
    .validate(attrs) → custom checks
            ↓
    validated_data (clean + safe)
            ↓
    .create(validated_data) → save to DB
            ↓
    New User object
"""
class RegisterSerializer(serializers.ModelSerializer):
    # Defining "templates" for data fields what the incoming data SHOULD match
    # w/o=True means the fields are accepted as INPUT but should not be included in the
    # serialized output when data is returned to the client, so pw can go in, but not out.
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)
    


    """
        * The Meta class tells DRF:
        * Which model (User) we are serializing.
        * Which fields from that model we will expose in the API.
        * Here, plus our extra password2 (not part of the model, but part of validation).
    """
    class Meta:
        model = User
        fields = ('email', 'first_name', 'last_name', 'password', 'password2')

    def validate(self, attrs):
        ###############
        # recaptcha_token = attrs.get("recaptcha")
        # if not recaptcha_token:
        #     raise serializers.ValidationError({"recaptcha": "reCAPTCHA token is required."})

        # if not verify_recaptcha(recaptcha_token):
        #     raise serializers.ValidationError({"recaptcha": "Invalid reCAPTCHA."})
        ###############
        
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get("first_name", ""),  # safe .get()
            last_name=validated_data.get("last_name", ""),    # safe .get()
        )
        return user

######

class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

#####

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

        # Django's built-in password validation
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
    # Defining "templates" for data fields what the incoming data SHOULD match
    # w/o=True means the fields are accepted as INPUT but should not be included in the
    # serialized output when data is returned to the client, so pw can go in, but not out.
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    # Here we check the incoming data against those templates
    def validate(self, attrs):
        uid = attrs.get("uid")
        token = attrs.get("token")
        new_password = attrs.get("new_password")
        confirm_password = attrs.get("confirm_password")

        # Check matching passwords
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

        # Save user for later in .save()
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

        # required fields
        if skip_check:
           
            
            # Since the data will be used to create a model instance, 
            # we must ensure required fields are still checked.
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

##### not tested yet this portion, problem is invalid addresses not declined
            if not match_city or not match_postcode:
                raise serializers.ValidationError("Geoapify could not determine a city/postcode for this address.")

            if match_city != input_city or match_postcode != input_postcode:
                raise serializers.ValidationError(
                    f"Provided city/postcode ({input_city} {input_postcode}) does not match validated location ({match_city} {match_postcode})."
                )
####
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

