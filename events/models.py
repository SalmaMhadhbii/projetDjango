
from django.db import models
from django.conf import settings


class Event(models.Model):

    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        PENDING = 'pending', 'Pending'
        PUBLISHED = 'published', 'Published'
        REJECTED = 'rejected', 'Rejected'
        CANCELLED = 'cancelled', 'Cancelled'

    class Category(models.TextChoices):
        MUSIC = 'music', 'Music'
        SPORTS = 'sports', 'Sports'
        TECHNOLOGY = 'technology', 'Technology'
        ART = 'art', 'Art'
        OTHER = 'other', 'Other'

    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.OTHER
    )
    location = models.CharField(max_length=255)

    event_date = models.DateTimeField()
    booking_deadline = models.DateTimeField()

    capacity = models.PositiveIntegerField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT
    )

    image = models.ImageField(
    upload_to='events/',
    blank=True,
    null=True
    )

    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='organized_events'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title