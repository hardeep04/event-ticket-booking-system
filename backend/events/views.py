
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated

from .models import Event
from .permissions import IsAdminUser
from .serializers import EventSerializer

from django.db.models import F
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import AddSeatsSerializer


class EventListCreateView(generics.ListCreateAPIView):
    serializer_class = EventSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAdminUser()]
        return [IsAuthenticated()]

    def get_queryset(self):
        if self.request.user.is_staff:
            queryset = Event.objects.all().order_by("date_time")
        else:
            queryset = Event.objects.filter(
                date_time__gt=timezone.now()
            ).order_by("date_time")

        search = self.request.query_params.get("search")
        category = self.request.query_params.get("category")

        if search:
            queryset = queryset.filter(name__icontains=search)

        if category:
            queryset = queryset.filter(category__iexact=category)

        return queryset



class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [IsAdminUser]

    http_method_names = ["get", "put", "patch", "delete", "head", "options"]


class AddSeatsView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        serializer = AddSeatsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        updated = Event.objects.filter(pk=pk).update(
            seats_available=F("seats_available") + serializer.validated_data["seats"]
        )

        if not updated:
            from django.http import Http404
            raise Http404

        event = Event.objects.get(pk=pk)

        return Response(
            EventSerializer(event).data,
            status=status.HTTP_200_OK,
        )