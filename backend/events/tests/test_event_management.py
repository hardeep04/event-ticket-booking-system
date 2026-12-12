
import pytest
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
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
        username="normaluser",
        password="UserPass123!",
    )


@pytest.fixture
def event():
    return Event.objects.create(
        event_code="EVT001",
        name="Tech Conference",
        venue="Delhi",
        category="Technology",
        date_time=timezone.now() + timedelta(days=10),
        ticket_price=500,
        seats_available=100,
    )


def test_admin_can_update_event(api_client, admin_user, event):
    api_client.force_authenticate(user=admin_user)

    response = api_client.patch(
        f"/api/events/{event.id}/",
        {"name": "Updated Tech Conference"},
        format="json",
    )

    assert response.status_code == 200

    event.refresh_from_db()
    assert event.name == "Updated Tech Conference"


def test_admin_can_delete_event(api_client, admin_user, event):
    api_client.force_authenticate(user=admin_user)

    response = api_client.delete(f"/api/events/{event.id}/")

    assert response.status_code == 204
    assert not Event.objects.filter(id=event.id).exists()


def test_normal_user_cannot_update_event(api_client, normal_user, event):
    api_client.force_authenticate(user=normal_user)

    response = api_client.patch(
        f"/api/events/{event.id}/",
        {"name": "Unauthorized Update"},
        format="json",
    )

    assert response.status_code == 403

    event.refresh_from_db()
    assert event.name == "Tech Conference"


def test_normal_user_cannot_delete_event(api_client, normal_user, event):
    api_client.force_authenticate(user=normal_user)

    response = api_client.delete(f"/api/events/{event.id}/")

    assert response.status_code == 403
    assert Event.objects.filter(id=event.id).exists()


def test_unauthenticated_user_cannot_update_or_delete_event(
    api_client, event
):
    update_response = api_client.patch(
        f"/api/events/{event.id}/",
        {"name": "Unauthorized Update"},
        format="json",
    )

    delete_response = api_client.delete(f"/api/events/{event.id}/")

    assert update_response.status_code == 401
    assert delete_response.status_code == 401
    assert Event.objects.filter(id=event.id).exists()
