
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Sum, Count, Q
from django.utils import timezone
from django.http import HttpResponseForbidden
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator

from events.models import Event
from .models import Reservation
from .forms import ReservationForm


@login_required
def create_reservation(request, event_id):

    if request.user.role != 'participant':
        return HttpResponseForbidden(
            "Accès réservé aux participants."
        )

    event = get_object_or_404(Event, id=event_id)

    # Vérifier immédiatement si l'événement est complet
    reserved_places = Reservation.objects.filter(
        event=event,
        status=Reservation.Status.CONFIRMED
    ).aggregate(
        total=Sum('number_of_places')
    )['total'] or 0

    available_places = event.capacity - reserved_places

    if available_places <= 0:
        messages.error(
            request,
            "Cet événement est complet. Aucune réservation n'est possible."
        )
        return redirect('events:event_detail', pk=event.id)

    if request.method == 'POST':

        form = ReservationForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                event = Event.objects.select_for_update().get(
                    id=event_id
                )

                if event.status != Event.Status.PUBLISHED:

                    messages.error(
                        request,
                        "Cet événement n'est pas disponible."
                    )

                elif event.event_date <= timezone.now():

                    messages.error(
                        request,
                        "Impossible de réserver un événement déjà passé."
                    )

                elif event.booking_deadline <= timezone.now():

                    messages.error(
                        request,
                        "La date limite de réservation est dépassée."
                    )

                else:

                    existing_reservation = Reservation.objects.filter(
                        participant=request.user,
                        event=event,
                        status=Reservation.Status.CONFIRMED
                    ).exists()

                    if existing_reservation:

                        messages.warning(
                            request,
                            "Vous avez déjà une réservation confirmée pour cet événement."
                        )

                    else:

                        reserved_places = Reservation.objects.filter(
                            event=event,
                            status=Reservation.Status.CONFIRMED
                        ).aggregate(
                            total=Sum('number_of_places')
                        )['total'] or 0

                        available_places = event.capacity - reserved_places

                        requested_places = form.cleaned_data[
                            'number_of_places'
                        ]

                        if available_places <= 0:

                            messages.error(
                                request,
                                "Cet événement est complet."
                            )

                        elif requested_places > available_places:

                            messages.error(
                                request,
                                f"Il ne reste que {available_places} place(s) disponible(s)."
                            )

                        else:

                            reservation = form.save(commit=False)
                            reservation.participant = request.user
                            reservation.event = event
                            reservation.status = Reservation.Status.CONFIRMED
                            reservation.save()

                            messages.success(
                                request,
                                "Votre réservation a été effectuée avec succès !"
                            )

                            return redirect(
                                'bookings:my_reservations'
                            )

    else:
        form = ReservationForm()

    # Recalculer les places disponibles avant l'affichage
    reserved_places = Reservation.objects.filter(
        event=event,
        status=Reservation.Status.CONFIRMED
    ).aggregate(
        total=Sum('number_of_places')
    )['total'] or 0

    available_places = event.capacity - reserved_places

    # Si l'événement est devenu complet entre-temps
    if available_places <= 0:
        messages.error(
            request,
            "Cet événement est complet. Aucune réservation n'est possible."
        )
        return redirect('events:event_detail', pk=event.id)

    return render(
        request,
        'bookings/reservation_form.html',
        {
            'form': form,
            'event': event,
            'available_places': available_places
        }
    )


@login_required
def my_reservations(request):

    # Récupérer uniquement les réservations du participant connecté
    reservations = Reservation.objects.filter(
        participant=request.user
    ).select_related(
        'event'
    ).order_by('-reservation_date')

    return render(
        request,
        'bookings/my_reservations.html',
        {
            'reservations': reservations
        }
    )


@login_required
@require_POST
def cancel_reservation(request, reservation_id):

    # Verrouiller la réservation pendant son annulation
    with transaction.atomic():

        reservation = get_object_or_404(
            Reservation.objects.select_for_update(),
            id=reservation_id,
            participant=request.user
        )

        if reservation.status == Reservation.Status.CANCELLED:

            messages.warning(
                request,
                "Cette réservation est déjà annulée."
            )

        else:

            reservation.status = Reservation.Status.CANCELLED

            reservation.save(
                update_fields=['status']
            )

            messages.success(
                request,
                "Votre réservation a été annulée avec succès."
            )

    return redirect('bookings:my_reservations')


@login_required
def organizer_reservations(request):

    # Vérifier que l'utilisateur est un organisateur
    if request.user.role != 'organizer':
        return HttpResponseForbidden(
            "Accès réservé aux organisateurs."
        )

    # Récupérer les événements de l'organisateur connecté
    events = Event.objects.filter(
        organizer=request.user
    ).order_by('title')

    # Récupérer les réservations de ses événements
    all_reservations = Reservation.objects.filter(
        event__organizer=request.user
    )

    # Récupérer les filtres envoyés par le formulaire
    selected_event = request.GET.get('event', '')
    search_query = request.GET.get('search', '').strip()

    reservations = all_reservations.select_related(
        'participant',
        'event'
    )

    # Filtrer par événement
    if selected_event:
        reservations = reservations.filter(
            event_id=selected_event
        )

    # Rechercher par nom d'utilisateur ou adresse e-mail
    if search_query:
        reservations = reservations.filter(
            Q(participant__username__icontains=search_query) |
            Q(participant__email__icontains=search_query)
        )

    # Trier les réservations
    reservations = reservations.order_by(
        '-reservation_date'
    )

    # Calculer les statistiques générales
    statistics = all_reservations.aggregate(
        confirmed_count=Count(
            'id',
            filter=Q(status=Reservation.Status.CONFIRMED)
        ),
        cancelled_count=Count(
            'id',
            filter=Q(status=Reservation.Status.CANCELLED)
        ),
        confirmed_places=Sum(
            'number_of_places',
            filter=Q(status=Reservation.Status.CONFIRMED)
        )
    )

    # Pagination : 10 réservations par page
    paginator = Paginator(reservations, 10)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'bookings/organizer_reservations.html',
        {
            'reservations': page_obj,
            'page_obj': page_obj,
            'statistics': statistics,
            'events': events,
            'selected_event': selected_event,
            'search_query': search_query
        }
    )


@login_required
def reservation_detail(request, reservation_id):

    # Vérifier que l'utilisateur est un organisateur
    if request.user.role != 'organizer':
        return HttpResponseForbidden(
            "Accès réservé aux organisateurs."
        )

    # Récupérer uniquement une réservation liée
    # à un événement de l'organisateur connecté
    reservation = get_object_or_404(
        Reservation.objects.select_related(
            'participant',
            'event'
        ),
        id=reservation_id,
        event__organizer=request.user
    )

    return render(
        request,
        'bookings/reservation_detail.html',
        {
            'reservation': reservation
        }
    )
