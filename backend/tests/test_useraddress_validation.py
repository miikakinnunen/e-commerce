# tests/test_useraddress_validation.py
import json
import pytest
from unittest.mock import patch, MagicMock
from users.serializers import UserAddressSerializer
import requests

# Helper to create a fake Geoapify response wrapper
def geo_feature(city="Kuopio", postcode="70600", country="Finland", confidence=0.9, result_type="building"):
    return {
        "features": [
            {
                "properties": {
                    "city": city,
                    "postcode": postcode,
                    "country": country,
                    "result_type": result_type,
                    "street": "Kotkankallionkatu",     # Street name
                    "housenumber": "6",               # House number
                    # Structure used in example code:
                    "rank": {"confidence": confidence},
                    "formatted": f"{city}, {postcode}, {country}",
                }
            }
        ]
    }

# Convenience payload builder
def base_payload(**overrides):
    payload = {
        "address_line1": "Kotkankallionkatu 6",
        "address_line2": "C 36",
        "city": "Kuopio",
        "postal_code": "70600",
        "country": "Finland",
        "phone_number": "010123456",
    }
    payload.update(overrides)
    return payload


@patch("users.serializers.requests.get")
def test_validate_success(mock_get):
    mock_resp = MagicMock()
    mock_resp.ok = True
    mock_resp.json.return_value = geo_feature()
    mock_get.return_value = mock_resp

    serializer = UserAddressSerializer(data=base_payload())
    assert serializer.is_valid(), f"unexpected errors: {serializer.errors}"


@patch("users.serializers.requests.get")
def test_validate_city_mismatch(mock_get):
    # Geoapify returns different city
    mock_resp = MagicMock()
    mock_resp.ok = True
    mock_resp.json.return_value = geo_feature(city="DifferentCity")
    mock_get.return_value = mock_resp

    serializer = UserAddressSerializer(data=base_payload())
    assert not serializer.is_valid()
    assert "city" in json.dumps(serializer.errors).lower() or "city" in str(serializer.errors).lower()


@patch("users.serializers.requests.get")
def test_validate_postcode_mismatch(mock_get):
    mock_resp = MagicMock()
    mock_resp.ok = True
    mock_resp.json.return_value = geo_feature(postcode="99999")
    mock_get.return_value = mock_resp

    serializer = UserAddressSerializer(data=base_payload())
    assert not serializer.is_valid()
    assert "postcode" in json.dumps(serializer.errors).lower() or "postcode" in str(serializer.errors).lower()


@patch("users.serializers.requests.get")
def test_validate_low_confidence(mock_get):
    mock_resp = MagicMock()
    mock_resp.ok = True
    mock_resp.json.return_value = geo_feature(confidence=0.2)  # low
    mock_get.return_value = mock_resp

    serializer = UserAddressSerializer(data=base_payload())
    assert not serializer.is_valid()
    assert "confident" in json.dumps(serializer.errors).lower() or "confidence" in str(serializer.errors).lower()


@patch("users.serializers.requests.get")
def test_validate_no_features(mock_get):
    mock_resp = MagicMock()
    mock_resp.ok = True
    mock_resp.json.return_value = {"features": []}
    mock_get.return_value = mock_resp

    serializer = UserAddressSerializer(data=base_payload())
    assert not serializer.is_valid()
    assert "could not find" in json.dumps(serializer.errors).lower() or "could not" in str(serializer.errors).lower()


@patch("users.serializers.requests.get")
def test_validate_request_exception(mock_get):
    mock_get.side_effect = requests.exceptions.RequestException("network fail")

    serializer = UserAddressSerializer(data=base_payload())
    assert not serializer.is_valid()
    assert any("geoapify" in str(e).lower() or "failed to connect" in str(e).lower()
               for e in serializer.errors.values())
