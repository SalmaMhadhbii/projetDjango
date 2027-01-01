from django import forms
from django.utils import timezone
from .models import Event


class EventForm(forms.ModelForm):

    class Meta:
        model = Event
        fields = [
            'title',
            'description',
            'category',
            'location',
            'event_date',
            'booking_deadline',
            'capacity',
            'status',
            'image',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['status'].choices = [
            (Event.Status.DRAFT, 'Draft'),
            (Event.Status.PENDING, 'Submit for approval'),
            (Event.Status.CANCELLED, 'Cancelled'),
        ]
        if self.instance.status in (Event.Status.PUBLISHED, Event.Status.REJECTED):
            self.initial['status'] = Event.Status.PENDING

    def clean(self):
        cleaned_data = super().clean()

        event_date = cleaned_data.get('event_date')
        booking_deadline = cleaned_data.get('booking_deadline')
        now = timezone.now()

        # Vérifier que la date de l'événement est future
        if event_date and event_date <= now:
            self.add_error(
                'event_date',
                "La date de l'événement doit être dans le futur."
            )

        # Vérifier que la date limite de réservation est future
        if booking_deadline and booking_deadline <= now:
            self.add_error(
                'booking_deadline',
                "La date limite de réservation doit être dans le futur."
            )

        # Vérifier que la date limite précède l'événement
        if event_date and booking_deadline:
            if booking_deadline >= event_date:
                self.add_error(
                    'booking_deadline',
                    "La date limite de réservation doit être antérieure à la date de l'événement."
                )

        return cleaned_data