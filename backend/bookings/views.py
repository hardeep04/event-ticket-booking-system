
from django.db import transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from events.models import Event
from .models import Booking
from .serializers import BookingCreateSerializer, MyBookingSerializer


class BookingCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = BookingCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        event_id = serializer.validated_data["event_id"]
        tickets = serializer.validated_data["tickets"]

        with transaction.atomic():
            try:
                event = Event.objects.select_for_update().get(pk=event_id)
            except Event.DoesNotExist:
                raise NotFound("Event not found.")

            if event.date_time <= timezone.now():
                raise ValidationError("This event has already started.")

            if tickets > event.seats_available:
                raise ValidationError(
                    "Not enough seats available."
                )

            total_price = event.ticket_price * tickets

            event.seats_available -= tickets
            event.save(update_fields=["seats_available"])

            booking = Booking.objects.create(
                user=request.user,
                event=event,
                tickets=tickets,
                total_price=total_price,
            )

        return Response(
            {
                "id": booking.id,
                "event_id": booking.event_id,
                "tickets": booking.tickets,
                "total_price": booking.total_price,
                "status": booking.status,
                "booked_at": booking.booked_at,
            },
            status=status.HTTP_201_CREATED,
        )





class MyBookingsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        bookings = (
            Booking.objects
            .filter(user=request.user)
            .select_related("event")
            .order_by("-booked_at")
        )

        serializer = MyBookingSerializer(bookings, many=True)
        return Response(serializer.data)



class BookingCancelView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        with transaction.atomic():
            try:
                booking = (
                    Booking.objects
                    .select_for_update()
                    .select_related("event")
                    .get(pk=pk, user=request.user)
                )
            except Booking.DoesNotExist:
                raise NotFound("Booking not found.")

            if booking.status == Booking.Status.CANCELLED:
                raise ValidationError("Booking has already been cancelled.")

            event = Event.objects.select_for_update().get(pk=booking.event_id)

            if event.date_time <= timezone.now():
                raise ValidationError(
                    "Cannot cancel a booking after the event has started."
                )

            event.seats_available += booking.tickets
            event.save(update_fields=["seats_available"])

            booking.status = Booking.Status.CANCELLED
            booking.save(update_fields=["status"])

        return Response(
            {
                "message": "Booking cancelled successfully.",
                "booking_id": booking.id,
                "status": booking.status,
            },
            status=status.HTTP_200_OK,
        )
