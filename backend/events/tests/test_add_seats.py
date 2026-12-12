
import pytest
from datetime import timedelta
from django.contrib.auth.models import User
from django.utils import timezone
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


def test_admin_can_add_seats(api_client, admin_user, event):
    api_client.force_authenticate(user=admin_user)

    response = api_client.post(
        f"/api/events/{event.id}/add-seats/",
        {"seats": 50},
        format="json",
    )

    assert response.status_code == 200

    event.refresh_from_db()
    assert event.seats_available == 150


def test_adding_seats_does_not_change_other_event_details(
    api_client, admin_user, event
):
    api_client.force_authenticate(user=admin_user)

    response = api_client.post(
        f"/api/events/{event.id}/add-seats/",
        {"seats": 25},
        format="json",
    )

    event.refresh_from_db()

    assert response.status_code == 200
    assert event.name == "Tech Conference"
    assert event.ticket_price == 500
    assert event.seats_available == 125


@pytest.mark.parametrize("seats", [0, -1, 1.5, "invalid"])
def test_admin_cannot_add_invalid_seat_quantity(
    api_client, admin_user, event, seats
):
    api_client.force_authenticate(user=admin_user)

    response = api_client.post(
        f"/api/events/{event.id}/add-seats/",
        {"seats": seats},
        format="json",
    )

    assert response.status_code == 400

    event.refresh_from_db()
    assert event.seats_available == 100


def test_normal_user_cannot_add_seats(api_client, normal_user, event):
    api_client.force_authenticate(user=normal_user)

    response = api_client.post(
        f"/api/events/{event.id}/add-seats/",
        {"seats": 50},
        format="json",
    )

    assert response.status_code == 403

    event.refresh_from_db()
    assert event.seats_available == 100


def test_unauthenticated_user_cannot_add_seats(api_client, event):
    response = api_client.post(
        f"/api/events/{event.id}/add-seats/",
        {"seats": 50},
        format="json",
    )

    assert response.status_code == 401

    event.refresh_from_db()
    assert event.seats_available == 100
