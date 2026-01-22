# users/utils.py

# 2FA imports
import pyotp
import qrcode
import io
import base64

# reCAPTCHA imports
import requests
from django.conf import settings


def generate_2fa_qr_code(user_email: str, secret: str) -> str:
    """
    Generate a base64 QR code for Google Authenticator setup.
    
    Args:
        user_email (str): Email of the user (used for labeling in the authenticator app).
        secret (str): The secret key to encode in the QR.

    Returns:
        str: Base64-encoded PNG QR image (safe to send in JSON).
    """
    # Build a provisioning URI (used by Authenticator apps)
    # Issuer = your project name, can be "DotComRetail"
    totp = pyotp.TOTP(secret)
    uri = totp.provisioning_uri(name=user_email, issuer_name="DotComRetail")

    # Create QR code
    qr = qrcode.make(uri)

    # Save to memory buffer
    buffer = io.BytesIO()
    qr.save(buffer, format="PNG")

    # Encode as base64 string
    qr_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")

    return qr_base64

######

def verify_recaptcha(token: str) -> bool:
    if settings.DISABLE_THROTTLING:
        return True
    """
    Verify reCAPTCHA token with Google.
    """
    url = "https://www.google.com/recaptcha/api/siteverify"
    data = {
        "secret": settings.RECAPTCHA_SECRET_KEY,
        "response": token,
    }
    response = requests.post(url, data=data)
    result = response.json()
    return result.get("success", False)
