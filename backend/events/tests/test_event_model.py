import pytest
from django.db import IntegrityError, transaction
from django.utils import timezone

from events.models import Event

pytestmark = pytest.mark.django_db


def test_event_can_be_created():
    event = Event.objects.create(
        event_code="EVT001",
        name="Tech Conference",
        venue="Delhi",
        category="Technology",
        date_time=timezone.now() + timezone.timedelta(days=10),
        ticket_price=500,
        seats_available=100,
    )

    assert event.name == "Tech Conference"
    assert event.event_code == "EVT001"
    assert event.seats_available == 100


def test_event_code_must_be_unique():
    event_data = {
        "event_code": "EVT001",
        "name": "Tech Conference",
        "venue": "Delhi",
        "category": "Technology",
        "date_time": timezone.now() + timezone.timedelta(days=10),
        "ticket_price": 500,
        "seats_available": 100,
    }

    Event.objects.create(**event_data)

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Event.objects.create(
                **{**event_data, "name": "Another Conference"}
            )
