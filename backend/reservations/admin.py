from django.contrib import admin
from .models import Reservation


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('user', 'book', 'branch', 'position_in_queue', 'status', 'reserved_at')
    list_filter = ('status',)
    search_fields = ('user__username', 'book__title')
