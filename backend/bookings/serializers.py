
from rest_framework import serializers

from .models import Booking

class BookingCreateSerializer(serializers.Serializer):
    event_id = serializers.IntegerField(min_value=1)
    tickets = serializers.IntegerField(min_value=1)



class BookingEventSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    event_code = serializers.CharField()
    name = serializers.CharField()
    venue = serializers.CharField()
    category = serializers.CharField()
    date_time = serializers.DateTimeField()
    ticket_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
    )


class MyBookingSerializer(serializers.ModelSerializer):
    event = BookingEventSerializer(read_only=True)

    class Meta:
        model = Booking
        fields = [
            "id",
            "event",
            "tickets",
            "total_price",
            "booked_at",
            "status",
        ]
