import pytest

@pytest.mark.django_db
def test_login_throttled(api_client, django_user_model):
    user = django_user_model.objects.create_user(
        email="test@example.com",
        password="TestPass123!"
    )

    for _ in range(10):
        api_client.post("/api/users/login/", {
            "email": "test@example.com",
            "password": "WrongPass"
        }, format="json")

    res = api_client.post("/api/users/login/", {
        "email": "test@example.com",
        "password": "WrongPass"
    }, format="json")

    assert res.status_code == 429
