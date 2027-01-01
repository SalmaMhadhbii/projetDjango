from django import forms

from events.models import Event


class SearchForm(forms.Form):
    q = forms.CharField(required=False, label='Search')
    category = forms.ChoiceField(
        required=False,
        choices=[('', 'All categories')] + Event.Category.choices,
    )
    date_from = forms.DateField(
        required=False, label='From',
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
    date_to = forms.DateField(
        required=False, label='To',
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
