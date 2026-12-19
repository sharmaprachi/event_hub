
from django.db import transaction
from rest_framework import serializers

from .models import Event, Reservation


class EventSerializer(serializers.ModelSerializer):

    reservations_count = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            'id',
            'title',
            'venue',
            'date',
            'total_seats',
            'available_seats',
            'status',
            'created_at',
            'reservations_count'
        ]

    def get_reservations_count(self, obj):
        return obj.reservations.filter(status='confirmed').count()

    def validate(self, data):
        total_seats = data.get(
            'total_seats',
            self.instance.total_seats if self.instance else None
        )

        available_seats = data.get(
            'available_seats',
            self.instance.available_seats if self.instance else None
        )

        if (
            total_seats is not None
            and available_seats is not None
            and available_seats > total_seats
        ):
            raise serializers.ValidationError(
                "Available seats cannot exceed total seats."
            )

        return data


class ReservationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Reservation
        fields = [
            'id',
            'event',
            'attendee_name',
            'attendee_email',
            'seats_reserved',
            'status',
            'created_at'
        ]

        read_only_fields = ['status', 'created_at']

    # Field-level validation
    def validate_seats_reserved(self, value):
        if value < 1:
            raise serializers.ValidationError(
                "At least one seat must be reserved."
            )

        return value

    # Object-level validation
    def validate(self, data):

        event = data.get(
            'event',
            self.instance.event if self.instance else None
        )

        seats = data.get(
            'seats_reserved',
            self.instance.seats_reserved if self.instance else None
        )

        if event is None or seats is None:
            return data

        if self.instance and self.instance.status == 'cancelled':
            raise serializers.ValidationError(
                "Cancelled reservations cannot be updated."
            )

        if event.status not in ['upcoming', 'ongoing']:
            raise serializers.ValidationError(
                "Reservations are allowed only for upcoming or ongoing events."
            )

        # Calculate how many additional seats are required
        if self.instance:
            if event.id == self.instance.event_id:
                seats_needed = seats - self.instance.seats_reserved
            else:
                seats_needed = seats
        else:
            seats_needed = seats

        if seats_needed > event.available_seats:
            raise serializers.ValidationError(
                f"Only {event.available_seats} additional seat(s) available."
            )

        return data

    # Create a new reservation and deduct seats
    @transaction.atomic
    def create(self, validated_data):

        event = validated_data['event']
        seats = validated_data['seats_reserved']

        event.available_seats -= seats
        event.save(update_fields=['available_seats'])

        return Reservation.objects.create(**validated_data)

    # Update reservation and adjust seat availability
    @transaction.atomic
    def update(self, instance, validated_data):

        old_event = instance.event
        old_seats = instance.seats_reserved

        new_event = validated_data.get('event', old_event)
        new_seats = validated_data.get('seats_reserved', old_seats)

        if old_event.id == new_event.id:

            # Same event: adjust only the difference
            difference = new_seats - old_seats

            new_event.available_seats -= difference
            new_event.save(update_fields=['available_seats'])

        else:

            # Different event: restore old seats
            old_event.available_seats += old_seats
            old_event.save(update_fields=['available_seats'])

            # Deduct seats from the new event
            new_event.available_seats -= new_seats
            new_event.save(update_fields=['available_seats'])

        return super().update(instance, validated_data)
