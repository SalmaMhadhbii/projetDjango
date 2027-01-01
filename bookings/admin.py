
from django.contrib import admin
from .models import Reservation


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'participant',
        'event',
        'number_of_places',
        'reservation_date',
        'status',
    )

    list_filter = (
        'status',
        'reservation_date',
        'event',
    )

    search_fields = (
        'participant__username',
        'participant__email',
        'event__title',
    )

    readonly_fields = (
        'reservation_date',
    )

    ordering = (
        '-reservation_date',
    )

    list_per_page = 20
