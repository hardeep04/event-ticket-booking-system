from django.shortcuts import render

# Create your views here.
from rest_framework import generics

from .models import Event
from .permissions import IsAdminUser
from .serializers import EventSerializer


class EventCreateView(generics.CreateAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [IsAdminUser]