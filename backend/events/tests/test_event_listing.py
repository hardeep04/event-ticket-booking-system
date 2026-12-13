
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
def normal_user():
    return User.objects.create_user(
        username="eventuser",
        password="UserPass123!",
    )


@pytest.fixture
def events():
    now = timezone.now()

    future_events = [
        Event.objects.create(
            event_code="EVT001",
            name="Python Conference",
            venue="Delhi",
            category="Technology",
            date_time=now + timedelta(days=10),
            ticket_price=500,
            seats_available=100,
        ),
        Event.objects.create(
            event_code="EVT002",
            name="Music Festival",
            venue="Mumbai",
            category="Music",
            date_time=now + timedelta(days=20),
            ticket_price=800,
            seats_available=200,
        ),
    ]

    Event.objects.create(
        event_code="EVT003",
        name="Past Technology Event",
        venue="Delhi",
        category="Technology",
        date_time=now - timedelta(days=5),
        ticket_price=300,
        seats_available=0,
    )

    return future_events


def test_authenticated_user_can_view_upcoming_events(
    api_client, normal_user, events
):
    api_client.force_authenticate(user=normal_user)

    response = api_client.get("/api/events/")

    assert response.status_code == 200
    assert len(response.data) == 2
    assert {event["event_code"] for event in response.data} == {
        "EVT001",
        "EVT002",
    }


def test_event_listing_excludes_past_events(
    api_client, normal_user, events
):
    api_client.force_authenticate(user=normal_user)

    response = api_client.get("/api/events/")

    event_codes = {event["event_code"] for event in response.data}

    assert "EVT003" not in event_codes


def test_user_can_search_events_by_name(
    api_client, normal_user, events
):
    api_client.force_authenticate(user=normal_user)

    response = api_client.get("/api/events/?search=Python")

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["event_code"] == "EVT001"


def test_user_can_filter_events_by_category(
    api_client, normal_user, events
):
    api_client.force_authenticate(user=normal_user)

    response = api_client.get("/api/events/?category=Music")

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["event_code"] == "EVT002"


def test_unauthenticated_user_cannot_view_events(api_client, events):
    response = api_client.get("/api/events/")

    assert response.status_code == 401


def test_admin_can_view_all_events_including_past(
    api_client, events
):
    admin_user = User.objects.create_superuser(
        username="eventadmin",
        email="eventadmin@example.com",
        password="AdminPass123!",
    )
    api_client.force_authenticate(user=admin_user)

    response = api_client.get("/api/events/")

    assert response.status_code == 200
    assert len(response.data) == 3

    event_codes = {event["event_code"] for event in response.data}

    assert event_codes == {"EVT001", "EVT002", "EVT003"}