from django.utils import timezone
from django.contrib import admin
from .models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'category',
        'location',
        'event_date',
        'capacity',
        'status',
        'organizer'
    )

    list_filter = ('category', 'status')
    search_fields = ('title', 'location')
    actions = ('approve_events', 'reject_events', 'cancel_events')

    @admin.action(description='Approve selected pending events')
    def approve_events(self, request, queryset):
        count = queryset.filter(
            status=Event.Status.PENDING,
            event_date__gt=timezone.now(),
        ).update(status=Event.Status.PUBLISHED)
        self.message_user(request, f'{count} event(s) published.')

    @admin.action(description='Reject selected pending events')
    def reject_events(self, request, queryset):
        count = queryset.filter(
            status=Event.Status.PENDING,
        ).update(status=Event.Status.REJECTED)
        self.message_user(request, f'{count} event(s) rejected.')

    @admin.action(description='Cancel selected events')
    def cancel_events(self, request, queryset):
        count = queryset.update(status=Event.Status.CANCELLED)
        self.message_user(request, f'{count} event(s) cancelled.')