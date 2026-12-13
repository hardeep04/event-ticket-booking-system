
import pytest
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APIClient

from events.models import Event
from bookings.models import Booking

pytestmark = pytest.mark.django_db


def test_jwt_user_can_access_protected_apis():
    user = User.objects.create_user(
        username="jwtuser",
        password="UserPass123!",
    )

    event = Event.objects.create(
        event_code="JWT001",
        name="JWT Conference",
        venue="Delhi",
        category="Technology",
        date_time=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("500.00"),
        seats_available=10,
    )

    client = APIClient()

    login_response = client.post(
        "/api/auth/login/",
        {
            "username": "jwtuser",
            "password": "UserPass123!",
        },
        format="json",
    )

    assert login_response.status_code == 200
    assert "access" in login_response.data

    client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {login_response.data['access']}"
    )

    events_response = client.get("/api/events/")

    assert events_response.status_code == 200
    assert any(
        item["id"] == event.id
        for item in events_response.data
    )

    booking_response = client.post(
        "/api/bookings/",
        {"event_id": event.id, "tickets": 2},
        format="json",
    )

    assert booking_response.status_code == 201
    assert Booking.objects.filter(user=user, event=event).count() == 1


def test_invalid_jwt_cannot_access_protected_apis():
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION="Bearer invalid-token")

    response = client.get("/api/events/")

    assert response.status_code == 401


def test_missing_jwt_cannot_access_protected_apis():
    response = APIClient().get("/api/events/")

    assert response.status_code == 401
