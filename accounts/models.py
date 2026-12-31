from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):

    class Role(models.TextChoices):
        ORGANIZER = 'organizer', 'Organizer'
        PARTICIPANT = 'participant', 'Participant'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.PARTICIPANT
    )

    def __str__(self):
        return self.username

