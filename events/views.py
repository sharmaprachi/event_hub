
from django.db import transaction

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Event, Reservation
from .serializers import EventSerializer, ReservationSerializer


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer

    def get_queryset(self):
        queryset = Event.objects.all()

        event_status = self.request.query_params.get('status')
        venue = self.request.query_params.get('venue')

        if event_status:
            queryset = queryset.filter(status=event_status)

        if venue:
            queryset = queryset.filter(venue__icontains=venue)

        return queryset


class ReservationViewSet(viewsets.ModelViewSet):
    serializer_class = ReservationSerializer

    def get_queryset(self):
        queryset = Reservation.objects.all()

        event_id = self.request.query_params.get('event_id')

        if event_id:
            queryset = queryset.filter(event_id=event_id)

        return queryset

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        reservation = self.get_object()

        # Restore seats only if reservation is confirmed
        if reservation.status == 'confirmed':
            event = reservation.event
            event.available_seats += reservation.seats_reserved
            event.save(update_fields=['available_seats'])

        reservation.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)

    @transaction.atomic
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        reservation = self.get_object()

        if reservation.status == 'cancelled':
            return Response(
                {"error": "Reservation is already cancelled."},
                status=status.HTTP_400_BAD_REQUEST
            )

        event = reservation.event
        event.available_seats += reservation.seats_reserved
        event.save(update_fields=['available_seats'])

        reservation.status = 'cancelled'
        reservation.save(update_fields=['status'])

        return Response(self.get_serializer(reservation).data)
