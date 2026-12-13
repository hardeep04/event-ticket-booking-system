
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
def users():
    first = User.objects.create_user(
        username="canceluser",
        password="UserPass123!",
    )
    second = User.objects.create_user(
        username="otheruser",
        password="UserPass123!",
    )
    return first, second


@pytest.fixture
def event():
    return Event.objects.create(
        event_code="CANCEL001",
        name="Music Festival",
        venue="Mumbai",
        category="Music",
        date_time=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("800.00"),
        seats_available=10,
    )


@pytest.fixture
def booking(users, event):
    return Booking.objects.create(
        user=users[0],
        event=event,
        tickets=2,
        total_price=Decimal("1600.00"),
    )


@pytest.fixture
def client(users):
    api_client = APIClient()
    api_client.force_authenticate(user=users[0])
    return api_client


def test_user_can_cancel_their_booking(client, booking):
    response = client.post(
        f"/api/bookings/{booking.id}/cancel/"
    )

    assert response.status_code == 200

    booking.refresh_from_db()
    assert booking.status == "CANCELLED"


def test_cancellation_restores_available_seats(client, booking, event):
    response = client.post(
        f"/api/bookings/{booking.id}/cancel/"
    )

    assert response.status_code == 200

    event.refresh_from_db()
    assert event.seats_available == 12


def test_user_cannot_cancel_another_users_booking(
    client, users, event
):
    other_booking = Booking.objects.create(
        user=users[1],
        event=event,
        tickets=3,
        total_price=Decimal("2400.00"),
    )

    response = client.post(
        f"/api/bookings/{other_booking.id}/cancel/"
    )

    assert response.status_code == 404

    other_booking.refresh_from_db()
    assert other_booking.status == "CONFIRMED"

    event.refresh_from_db()
    assert event.seats_available == 10


def test_booking_cannot_be_cancelled_twice(client, booking, event):
    first_response = client.post(
        f"/api/bookings/{booking.id}/cancel/"
    )
    assert first_response.status_code == 200

    second_response = client.post(
        f"/api/bookings/{booking.id}/cancel/"
    )
    assert second_response.status_code == 400

    event.refresh_from_db()
    assert event.seats_available == 12


def test_booking_cannot_be_cancelled_after_event_starts(
    client, booking, event
):
    event.date_time = timezone.now() - timedelta(minutes=1)
    event.save()

    response = client.post(
        f"/api/bookings/{booking.id}/cancel/"
    )

    assert response.status_code == 400

    booking.refresh_from_db()
    assert booking.status == "CONFIRMED"

    event.refresh_from_db()
    assert event.seats_available == 10


def test_unauthenticated_user_cannot_cancel_booking(booking):
    response = APIClient().post(
        f"/api/bookings/{booking.id}/cancel/"
    )

    assert response.status_code == 401

    booking.refresh_from_db()
    assert booking.status == "CONFIRMED"
