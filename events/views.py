from django.urls import reverse_lazy
from django.views.generic import (
    CreateView, DeleteView, ListView,
    DetailView, TemplateView, UpdateView
)
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.utils import timezone
from django.db import models
from django.db.models import Sum

from events.forms import EventForm
from .models import Event


class EventListView(ListView):
    model = Event
    template_name = 'event_list.html'
    context_object_name = 'events'

    def get_queryset(self):
        return Event.objects.filter(status=Event.Status.PUBLISHED)


class EventDetailView(LoginRequiredMixin, DetailView):
    model = Event
    template_name = 'event_detail.html'
    context_object_name = 'event'

    def get_queryset(self):
        user = self.request.user

        if user.role == 'organizer':
            return Event.objects.filter(
                models.Q(organizer=user) |
                models.Q(status=Event.Status.PUBLISHED)
            ).distinct()

        return Event.objects.filter(
            status=Event.Status.PUBLISHED
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        event = self.object

        reserved_places = event.reservations.filter(
            status='confirmed'
        ).aggregate(
            total=Sum('number_of_places')
        )['total'] or 0

        context['available_places'] = (
            event.capacity - reserved_places
        )

        context['now'] = timezone.now()

        return context
class EventCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Event
    form_class = EventForm
    template_name = 'event_form.html'
    success_url = reverse_lazy('events:event_list')

    def test_func(self):
        return self.request.user.role == 'organizer'

    def form_valid(self, form):
        form.instance.organizer = self.request.user
        return super().form_valid(form)


class EventUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Event
    form_class = EventForm
    template_name = 'event_form.html'
    success_url = reverse_lazy('events:event_list')

    def test_func(self):
        event = self.get_object()

        return (
            self.request.user.role == 'organizer'
            and event.organizer == self.request.user
        )

class EventDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Event
    template_name = 'event_confirm_delete.html'
    success_url = reverse_lazy('events:event_list')

    def test_func(self):
        event = self.get_object()

        return (
            self.request.user.role == 'organizer'
            and event.organizer == self.request.user
        )

class OrganizerDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = 'organizer_dashboard.html'

    def test_func(self):
        return self.request.user.role == 'organizer'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        events = Event.objects.filter(organizer=self.request.user)

        context['events'] = events
        context['total_events'] = events.count()
        context['draft_events'] = events.filter(status=Event.Status.DRAFT).count()
        context['published_events'] = events.filter(status=Event.Status.PUBLISHED).count()
        context['cancelled_events'] = events.filter(status=Event.Status.CANCELLED).count()

        return context