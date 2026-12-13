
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
        username="firstuser",
        password="UserPass123!",
    )
    second = User.objects.create_user(
        username="seconduser",
        password="UserPass123!",
    )
    return first, second


@pytest.fixture
def event():
    return Event.objects.create(
        event_code="MYBOOK001",
        name="Developer Conference",
        venue="Pune",
        category="Technology",
        date_time=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("750.00"),
        seats_available=20,
    )


@pytest.fixture
def client(users):
    api_client = APIClient()
    api_client.force_authenticate(user=users[0])
    return api_client


def test_user_can_view_their_bookings(client, users, event):
    booking = Booking.objects.create(
        user=users[0],
        event=event,
        tickets=2,
        total_price=Decimal("1500.00"),
    )

    response = client.get("/api/bookings/my/")

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["id"] == booking.id
    assert response.data[0]["event"]["name"] == "Developer Conference"
    assert response.data[0]["tickets"] == 2
    assert Decimal(str(response.data[0]["total_price"])) == Decimal("1500.00")
    assert response.data[0]["status"] == "CONFIRMED"


def test_user_cannot_see_other_users_bookings(client, users, event):
    Booking.objects.create(
        user=users[1],
        event=event,
        tickets=3,
        total_price=Decimal("2250.00"),
    )

    response = client.get("/api/bookings/my/")

    assert response.status_code == 200
    assert response.data == []


def test_user_sees_only_their_own_bookings(client, users, event):
    own_booking = Booking.objects.create(
        user=users[0],
        event=event,
        tickets=1,
        total_price=Decimal("750.00"),
    )

    Booking.objects.create(
        user=users[1],
        event=event,
        tickets=2,
        total_price=Decimal("1500.00"),
    )

    response = client.get("/api/bookings/my/")

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["id"] == own_booking.id


def test_unauthenticated_user_cannot_view_bookings():
    response = APIClient().get("/api/bookings/my/")

    assert response.status_code == 401
