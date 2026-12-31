from django import forms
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

        widgets = {
            'event_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),
            'booking_deadline': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),
        }