from django.db.models import Q
from django.utils import timezone
from django.views.generic import ListView

from events.models import Event

from .forms import SearchForm


def upcoming_events():
    return Event.objects.filter(
        status=Event.Status.PUBLISHED,
        event_date__gte=timezone.now(),
    ).order_by('event_date')


class HomeView(ListView):
    template_name = 'core/home.html'
    context_object_name = 'events'

    def get_queryset(self):
        return upcoming_events()[:3]


class CatalogueView(ListView):
    template_name = 'core/catalogue.html'
    context_object_name = 'events'
    paginate_by = 6

    def get_queryset(self):
        events = upcoming_events()
        self.form = SearchForm(self.request.GET)
        self.form.is_valid()
        data = self.form.cleaned_data

        if data.get('q'):
            events = events.filter(
                Q(title__icontains=data['q']) |
                Q(description__icontains=data['q'])
            )
        if data.get('category'):
            events = events.filter(category=data['category'])
        if data.get('date_from'):
            events = events.filter(event_date__date__gte=data['date_from'])
        if data.get('date_to'):
            events = events.filter(event_date__date__lte=data['date_to'])
        return events

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = self.form
        return context