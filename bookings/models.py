
from django.db import models
from django.conf import settings
from events.models import Event


class Reservation(models.Model):

    class Status(models.TextChoices):
        CONFIRMED = 'confirmed', 'Confirmée'
        CANCELLED = 'cancelled', 'Annulée'

    participant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reservations'
    )

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='reservations'
    )

    number_of_places = models.PositiveIntegerField(default=1)

    reservation_date = models.DateTimeField(auto_now_add=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.CONFIRMED
    )

    def __str__(self):
        return (
            f"{self.participant.username} - "
            f"{self.event.title} ({self.get_status_display()})"
        )
