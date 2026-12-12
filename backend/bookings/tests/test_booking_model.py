
import pytest
from datetime import timedelta
from decimal import Decimal
from django.contrib.auth.models import User
from django.utils import timezone

from events.models import Event
from bookings.models import Booking

pytestmark = pytest.mark.django_db


def test_booking_stores_required_information():
    user = User.objects.create_user(
        username="bookinguser",
        password="UserPass123!",
    )

    event = Event.objects.create(
        event_code="EVT001",
        name="Tech Conference",
        venue="Delhi",
        category="Technology",
        date_time=timezone.now() + timedelta(days=10),
        ticket_price=500,
        seats_available=100,
    )

    booking = Booking.objects.create(
        user=user,
        event=event,
        tickets=2,
        total_price=Decimal("1000.00"),
    )

    assert booking.user == user
    assert booking.event == event
    assert booking.tickets == 2
    assert booking.total_price == Decimal("1000.00")
    assert booking.status == "CONFIRMED"
    assert booking.booked_at is not None


def test_booking_status_defaults_to_confirmed():
    user = User.objects.create_user(
        username="anotheruser",
        password="UserPass123!",
    )

    event = Event.objects.create(
        event_code="EVT002",
        name="Music Festival",
        venue="Mumbai",
        category="Music",
        date_time=timezone.now() + timedelta(days=15),
        ticket_price=800,
        seats_available=50,
    )

    booking = Booking.objects.create(
        user=user,
        event=event,
        tickets=1,
        total_price=Decimal("800.00"),
    )

    assert booking.status == "CONFIRMED"
