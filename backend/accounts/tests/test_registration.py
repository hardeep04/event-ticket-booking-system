import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db


@pytest.fixture
def api_client():
    return APIClient()


def test_user_can_register(api_client):
    response = api_client.post(
        "/api/auth/register/",
        {
            "username": "testuser",
            "email": "test@example.com",
            "password": "StrongPass123!",
        },
        format="json",
    )

    assert response.status_code == 201
    assert User.objects.filter(username="testuser").exists()

    user = User.objects.get(username="testuser")
    assert user.email == "test@example.com"
    assert user.check_password("StrongPass123!")
    assert user.password != "StrongPass123!"


def test_registration_rejects_duplicate_email(api_client):
    User.objects.create_user(
        username="existinguser",
        email="test@example.com",
        password="ExistingPass123!",
    )

    response = api_client.post(
        "/api/auth/register/",
        {
            "username": "newuser",
            "email": "test@example.com",
            "password": "StrongPass123!",
        },
        format="json",
    )

    assert response.status_code == 400
    assert not User.objects.filter(username="newuser").exists()


def test_registration_does_not_allow_admin_privilege_escalation(api_client):
    response = api_client.post(
        "/api/auth/register/",
        {
            "username": "normaluser",
            "email": "normal@example.com",
            "password": "StrongPass123!",
            "is_staff": True,
            "is_superuser": True,
        },
        format="json",
    )

    assert response.status_code == 201

    user = User.objects.get(username="normaluser")
    assert user.is_staff is False
    assert user.is_superuser is False
