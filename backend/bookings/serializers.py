
from rest_framework import serializers


class BookingCreateSerializer(serializers.Serializer):
    event_id = serializers.IntegerField(min_value=1)
    tickets = serializers.IntegerField(min_value=1)
