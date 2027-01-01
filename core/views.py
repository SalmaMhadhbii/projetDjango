from django.utils import timezone
from django.views.generic import ListView

from events.models import Event


class HomeView(ListView):
    template_name = 'core/home.html'
    context_object_name = 'events'

    def get_queryset(self):
        return Event.objects.filter(
            status=Event.Status.PUBLISHED,
            event_date__gte=timezone.now(),
        ).order_by('event_date')[:3]