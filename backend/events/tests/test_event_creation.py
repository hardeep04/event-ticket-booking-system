
import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient

from events.models import Event

pytestmark = pytest.mark.django_db


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin_user():
    return User.objects.create_superuser(
        username="admin",
        email="admin@example.com",
        password="AdminPass123!",
    )


@pytest.fixture
def normal_user():
    return User.objects.create_user(
        username="user",
        email="user@example.com",
        password="UserPass123!",
    )


@pytest.fixture
def event_data():
    return {
        "event_code": "EVT001",
        "name": "Tech Conference",
        "venue": "Delhi",
        "category": "Technology",
        "date_time": "2027-06-15T10:00:00Z",
        "ticket_price": "500.00",
        "seats_available": 100,
    }


def test_admin_can_create_event(api_client, admin_user, event_data):
    api_client.force_authenticate(user=admin_user)

    response = api_client.post(
        "/api/events/",
        event_data,
        format="json",
    )

    assert response.status_code == 201
    assert Event.objects.filter(event_code="EVT001").exists()


def test_normal_user_cannot_create_event(api_client, normal_user, event_data):
    api_client.force_authenticate(user=normal_user)

    response = api_client.post(
        "/api/events/",
        event_data,
        format="json",
    )

    assert response.status_code == 403
    assert Event.objects.count() == 0


def test_unauthenticated_user_cannot_create_event(api_client, event_data):
    response = api_client.post(
        "/api/events/",
        event_data,
        format="json",
    )

    assert response.status_code == 401
    assert Event.objects.count() == 0


def test_event_creation_rejects_duplicate_event_code(
    api_client, admin_user, event_data
):
    api_client.force_authenticate(user=admin_user)

    first_response = api_client.post(
        "/api/events/",
        event_data,
        format="json",
    )

    second_response = api_client.post(
        "/api/events/",
        {**event_data, "name": "Another Conference"},
        format="json",
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 400
    assert Event.objects.count() == 1
