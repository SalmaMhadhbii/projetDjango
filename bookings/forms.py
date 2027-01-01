
from django import forms
from .models import Reservation


class ReservationForm(forms.ModelForm):

    class Meta:
        model = Reservation
        fields = ['number_of_places']

        labels = {
            'number_of_places': 'Nombre de places',
        }

        widgets = {
    'number_of_places': forms.NumberInput(attrs={
        'class': 'form-control form-control-lg',
        'min': 1,
        'placeholder': 'Enter the number of places'
    })
}

    def clean_number_of_places(self):
        number = self.cleaned_data.get('number_of_places')

        if number is None or number < 1:
            raise forms.ValidationError(
            "Le nombre de places doit être supérieur à zéro."
        )

        return number
