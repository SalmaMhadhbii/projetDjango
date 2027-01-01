
from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.utils import timezone

from events.models import Event
from .models import Reservation


User = get_user_model()


class ReservationTests(TestCase):

    def setUp(self):

        # Créer deux participants
        self.participant = User.objects.create_user(
            username='participant1',
            email='participant1@test.com',
            password='test12345',
            role='participant'
        )

        self.other_participant = User.objects.create_user(
            username='participant2',
            email='participant2@test.com',
            password='test12345',
            role='participant'
        )

        # Créer deux organisateurs
        self.organizer = User.objects.create_user(
            username='organizer1',
            email='organizer1@test.com',
            password='test12345',
            role='organizer'
        )

        self.other_organizer = User.objects.create_user(
            username='organizer2',
            email='organizer2@test.com',
            password='test12345',
            role='organizer'
        )

        # Dates d'un événement futur
        self.future_date = timezone.now() + timedelta(days=5)
        self.deadline = timezone.now() + timedelta(days=3)

        # Créer un événement publié
        self.event = Event.objects.create(
            title='Test Event',
            description='Description de test',
            category=Event.Category.OTHER,
            location='Tunis',
            event_date=self.future_date,
            booking_deadline=self.deadline,
            capacity=10,
            status=Event.Status.PUBLISHED,
            organizer=self.organizer
        )

        self.reserve_url = reverse(
            'bookings:create_reservation',
            args=[self.event.id]
        )

    # 1. Un participant connecté peut réserver
    def test_participant_can_create_reservation(self):

        self.client.force_login(self.participant)

        response = self.client.post(
            self.reserve_url,
            {'number_of_places': 2}
        )

        self.assertRedirects(
            response,
            reverse('bookings:my_reservations')
        )

        self.assertTrue(
            Reservation.objects.filter(
                participant=self.participant,
                event=self.event,
                status=Reservation.Status.CONFIRMED,
                number_of_places=2
            ).exists()
        )

    # 2. Un utilisateur non connecté ne peut pas réserver
    def test_anonymous_user_cannot_reserve(self):

        response = self.client.get(self.reserve_url)

        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response.url)

    # 3. Un organisateur ne peut pas réserver
    def test_organizer_cannot_reserve(self):

        self.client.force_login(self.organizer)

        response = self.client.post(
            self.reserve_url,
            {'number_of_places': 1}
        )

        self.assertEqual(response.status_code, 403)

        self.assertEqual(
            Reservation.objects.count(),
            0
        )

    # 4. Une quantité égale à zéro est refusée
    def test_zero_places_are_rejected(self):

        self.client.force_login(self.participant)

        self.client.post(
            self.reserve_url,
            {'number_of_places': 0}
        )

        self.assertEqual(
            Reservation.objects.count(),
            0
        )

    # 5. Une quantité négative est refusée
    def test_negative_places_are_rejected(self):

        self.client.force_login(self.participant)

        self.client.post(
            self.reserve_url,
            {'number_of_places': -2}
        )

        self.assertEqual(
            Reservation.objects.count(),
            0
        )

    # 6. Une réservation supérieure à la capacité est refusée
    def test_reservation_exceeding_capacity_is_rejected(self):

        self.event.capacity = 3
        self.event.save()

        Reservation.objects.create(
            participant=self.other_participant,
            event=self.event,
            number_of_places=2,
            status=Reservation.Status.CONFIRMED
        )

        self.client.force_login(self.participant)

        self.client.post(
            self.reserve_url,
            {'number_of_places': 2}
        )

        self.assertEqual(
            Reservation.objects.filter(
                event=self.event
            ).count(),
            1
        )

    # 7. Une réservation confirmée occupe des places
    def test_confirmed_reservation_reduces_available_places(self):

        self.client.force_login(self.participant)

        self.client.post(
            self.reserve_url,
            {'number_of_places': 3}
        )

        response = self.client.get(self.reserve_url)

        self.assertEqual(
            response.context['available_places'],
            7
        )

    # 8. Une réservation annulée libère les places
    def test_cancelled_reservation_releases_places(self):

        reservation = Reservation.objects.create(
            participant=self.other_participant,
            event=self.event,
            number_of_places=4,
            status=Reservation.Status.CONFIRMED
        )

        self.client.force_login(self.other_participant)

        cancel_url = reverse(
            'bookings:cancel_reservation',
            args=[reservation.id]
        )

        response = self.client.post(cancel_url)

        self.assertRedirects(
            response,
            reverse('bookings:my_reservations')
        )

        reservation.refresh_from_db()

        self.assertEqual(
            reservation.status,
            Reservation.Status.CANCELLED
        )

        response = self.client.get(self.reserve_url)

        self.assertEqual(
            response.context['available_places'],
            10
        )

    # 9. Un participant ne peut pas consulter les réservations d'un autre
    def test_participant_cannot_see_another_participant_reservation(self):

        reservation = Reservation.objects.create(
            participant=self.other_participant,
            event=self.event,
            number_of_places=1
        )

        self.client.force_login(self.participant)

        response = self.client.get(
            reverse('bookings:my_reservations')
        )

        self.assertNotContains(
            response,
            'participant2'
        )

    # 10. Un participant ne peut pas annuler la réservation d'un autre
    def test_participant_cannot_cancel_another_reservation(self):

        reservation = Reservation.objects.create(
            participant=self.other_participant,
            event=self.event,
            number_of_places=1
        )

        self.client.force_login(self.participant)

        cancel_url = reverse(
            'bookings:cancel_reservation',
            args=[reservation.id]
        )

        response = self.client.post(cancel_url)

        self.assertEqual(response.status_code, 404)

        reservation.refresh_from_db()

        self.assertEqual(
            reservation.status,
            Reservation.Status.CONFIRMED
        )

    # 11. Un organisateur ne voit que ses propres réservations
    def test_organizer_sees_only_own_event_reservations(self):

        other_event = Event.objects.create(
            title='Other Event',
            description='Autre événement',
            category=Event.Category.OTHER,
            location='Sousse',
            event_date=self.future_date,
            booking_deadline=self.deadline,
            capacity=20,
            status=Event.Status.PUBLISHED,
            organizer=self.other_organizer
        )

        own_reservation = Reservation.objects.create(
            participant=self.participant,
            event=self.event,
            number_of_places=2
        )

        other_reservation = Reservation.objects.create(
            participant=self.other_participant,
            event=other_event,
            number_of_places=3
        )

        self.client.force_login(self.organizer)

        response = self.client.get(
            reverse('bookings:organizer_reservations')
        )

        self.assertEqual(response.status_code, 200)

        reservations = response.context['reservations']

        reservation_ids = [
            reservation.id
            for reservation in reservations
        ]

        self.assertIn(
            own_reservation.id,
            reservation_ids
        )

        self.assertNotIn(
            other_reservation.id,
            reservation_ids
        )

    # 12. Un événement passé ne peut pas être réservé
    def test_past_event_cannot_be_reserved(self):

        self.event.event_date = timezone.now() - timedelta(days=1)
        self.event.booking_deadline = timezone.now() + timedelta(days=1)
        self.event.save()

        self.client.force_login(self.participant)

        self.client.post(
            self.reserve_url,
            {'number_of_places': 1}
        )

        self.assertEqual(
            Reservation.objects.filter(
                event=self.event
            ).count(),
            0
        )

    # 13. Un événement non publié ne peut pas être réservé
    def test_unpublished_event_cannot_be_reserved(self):

        self.event.status = Event.Status.DRAFT
        self.event.save()

        self.client.force_login(self.participant)

        self.client.post(
            self.reserve_url,
            {'number_of_places': 1}
        )

        self.assertEqual(
            Reservation.objects.filter(
                event=self.event
            ).count(),
            0
        )

    # 14. Un participant ne peut pas effectuer deux réservations confirmées
    def test_participant_cannot_reserve_same_event_twice(self):

        Reservation.objects.create(
            participant=self.participant,
            event=self.event,
            number_of_places=2,
            status=Reservation.Status.CONFIRMED
        )

        self.client.force_login(self.participant)

        self.client.post(
            self.reserve_url,
            {'number_of_places': 1}
        )

        self.assertEqual(
            Reservation.objects.filter(
                participant=self.participant,
                event=self.event,
                status=Reservation.Status.CONFIRMED
            ).count(),
            1
        )
