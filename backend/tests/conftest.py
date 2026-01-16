import pytest
from rest_framework.test import APIClient

# tests/conftest.py
@pytest.fixture
def api_client():
    print("\n--- FIXTURE USED ---") # You should see this in 'pytest -s' output
    return APIClient(secure=True)