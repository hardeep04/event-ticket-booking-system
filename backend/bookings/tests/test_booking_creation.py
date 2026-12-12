
import pytest
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APIClient

from events.models import Event
from bookings.models import Booking

pytestmark = pytest.mark.django_db


@pytest.fixture
def user():
    return User.objects.create_user(
        username="ticketuser",
        password="UserPass123!",
    )


@pytest.fixture
def event():
    return Event.objects.create(
        event_code="BOOK001",
        name="Tech Conference",
        venue="Delhi",
        category="Technology",
        date_time=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("500.00"),
        seats_available=10,
    )


@pytest.fixture
def client(user):
    api_client = APIClient()
    api_client.force_authenticate(user=user)
    return api_client


def test_user_can_book_tickets(client, user, event):
    response = client.post(
        "/api/bookings/",
        {"event_id": event.id, "tickets": 2},
        format="json",
    )

    assert response.status_code == 201
    assert Booking.objects.count() == 1

    booking = Booking.objects.first()
    assert booking.user == user
    assert booking.event == event
    assert booking.tickets == 2
    assert booking.total_price == Decimal("1000.00")
    assert booking.status == "CONFIRMED"


def test_booking_reduces_available_seats(client, event):
    client.post(
        "/api/bookings/",
        {"event_id": event.id, "tickets": 3},
        format="json",
    )

    event.refresh_from_db()
    assert event.seats_available == 7


def test_user_cannot_book_more_than_available_seats(client, event):
    response = client.post(
        "/api/bookings/",
        {"event_id": event.id, "tickets": 11},
        format="json",
    )

    assert response.status_code == 400
    assert Booking.objects.count() == 0

    event.refresh_from_db()
    assert event.seats_available == 10


@pytest.mark.parametrize("tickets", [0, -1, 1.5, "invalid"])
def test_invalid_ticket_quantity_is_rejected(client, event, tickets):
    response = client.post(
        "/api/bookings/",
        {"event_id": event.id, "tickets": tickets},
        format="json",
    )

    assert response.status_code == 400
    assert Booking.objects.count() == 0

    event.refresh_from_db()
    assert event.seats_available == 10


def test_user_cannot_book_started_event(client, event):
    event.date_time = timezone.now() - timedelta(minutes=1)
    event.save()

    response = client.post(
        "/api/bookings/",
        {"event_id": event.id, "tickets": 1},
        format="json",
    )

    assert response.status_code == 400
    assert Booking.objects.count() == 0

    event.refresh_from_db()
    assert event.seats_available == 10


def test_unauthenticated_user_cannot_book(event):
    api_client = APIClient()

    response = api_client.post(
        "/api/bookings/",
        {"event_id": event.id, "tickets": 1},
        format="json",
    )

    assert response.status_code == 401
    assert Booking.objects.count() == 0
