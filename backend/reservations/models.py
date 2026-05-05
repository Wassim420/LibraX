from django.db import models
from django.conf import settings


class Reservation(models.Model):
    """Waitlist/hold for a book that is currently unavailable."""

    class Status(models.TextChoices):
        WAITING = 'waiting', 'Waiting'
        NOTIFIED = 'notified', 'Notified'
        FULFILLED = 'fulfilled', 'Fulfilled'
        EXPIRED = 'expired', 'Expired'
        CANCELLED = 'cancelled', 'Cancelled'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reservations'
    )
    book = models.ForeignKey(
        'catalog.Book', on_delete=models.CASCADE, related_name='reservations'
    )
    branch = models.ForeignKey(
        'branches.Branch', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='reservations'
    )
    position_in_queue = models.PositiveIntegerField(default=0)
    status = models.CharField(
        max_length=15, choices=Status.choices, default=Status.WAITING
    )
    reserved_at = models.DateTimeField(auto_now_add=True)
    notified_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    fulfilled_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['position_in_queue', 'reserved_at']
        unique_together = ('user', 'book')

    def __str__(self):
        return f"Reservation: {self.user.get_full_name()} → {self.book.title} (#{self.position_in_queue})"
