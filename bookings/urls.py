from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [

    path(
        'my-reservations/',
        views.my_reservations,
        name='my_reservations'
    ),

    path(
        'reserve/<int:event_id>/',
        views.create_reservation,
        name='create_reservation'
    ),

    path(
        'cancel/<int:reservation_id>/',
        views.cancel_reservation,
        name='cancel_reservation'
    ),

    path(
        'organizer-reservations/',
        views.organizer_reservations,
        name='organizer_reservations'
    ),

    path(
        'organizer-reservations/<int:reservation_id>/',
        views.reservation_detail,
        name='reservation_detail'
    ),

]