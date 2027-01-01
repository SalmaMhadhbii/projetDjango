from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from events.models import Event


class CoreTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('admin', 'admin@test.tn', 'pass12345')

    def create_event(self, title, days=5, status=Event.Status.PUBLISHED, category='art'):
        date = timezone.now() + timedelta(days=days)
        return Event.objects.create(
            title=title, description='Description', location='Tunis',
            category=category, event_date=date,
            booking_deadline=date - timedelta(days=1),
            capacity=20, status=status, organizer=self.admin,
        )

    def titles(self, url):
        return [e.title for e in self.client.get(url).context['events']]

    def test_home_shows_only_published_upcoming_events(self):
        self.create_event('Future')
        self.create_event('Past', days=-5)
        self.create_event('Pending', status=Event.Status.PENDING)
        self.assertEqual(self.titles(reverse('core:home')), ['Future'])

    def test_search_and_category_filter(self):
        self.create_event('Django workshop', category='technology')
        self.create_event('Concert', category='music')
        url = reverse('core:catalogue')
        self.assertEqual(self.titles(url + '?q=django'), ['Django workshop'])
        self.assertEqual(self.titles(url + '?category=music'), ['Concert'])

    def test_pagination(self):
        for i in range(8):
            self.create_event(f'Event {i}', days=i + 2)
        url = reverse('core:catalogue')
        self.assertEqual(len(self.titles(url)), 6)
        self.assertEqual(len(self.titles(url + '?page=2')), 2)

    def test_admin_approves_pending_event(self):
        event = self.create_event('Pending', status=Event.Status.PENDING)
        self.client.force_login(self.admin)
        self.client.post(reverse('admin:events_event_changelist'), {
            'action': 'approve_events', '_selected_action': [event.pk],
        })
        event.refresh_from_db()
        self.assertEqual(event.status, Event.Status.PUBLISHED)