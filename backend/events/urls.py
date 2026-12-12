
from django.urls import path

from .views import AddSeatsView, EventDetailView, EventListCreateView

urlpatterns = [
    path("", EventListCreateView.as_view(), name="event-list-create"),
    path("<int:pk>/", EventDetailView.as_view(), name="event-detail"),
    path("<int:pk>/add-seats/", AddSeatsView.as_view(), name="event-add-seats"),
]