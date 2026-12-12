import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def registered_user():
    return User.objects.create_user(
        username="testuser",
        email="test@example.com",
        password="StrongPass123!",
    )


def test_user_can_login_with_valid_credentials(api_client, registered_user):
    response = api_client.post(
        "/api/auth/login/",
        {
            "username": "testuser",
            "password": "StrongPass123!",
        },
        format="json",
    )

    assert response.status_code == 200
    assert "access" in response.data
    assert "refresh" in response.data


def test_login_rejects_incorrect_password(api_client, registered_user):
    response = api_client.post(
        "/api/auth/login/",
        {
            "username": "testuser",
            "password": "WrongPass123!",
        },
        format="json",
    )

    assert response.status_code == 401


def test_login_rejects_nonexistent_user(api_client):
    response = api_client.post(
        "/api/auth/login/",
        {
            "username": "unknownuser",
            "password": "StrongPass123!",
        },
        format="json",
    )

    assert response.status_code == 401
