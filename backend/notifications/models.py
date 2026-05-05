from django.db import models
from django.conf import settings


class Notification(models.Model):
    """In-app notification."""

    class NotificationType(models.TextChoices):
        RENTAL_DUE = 'rental_due', 'Rental Due Soon'
        RENTAL_OVERDUE = 'rental_overdue', 'Rental Overdue'
        RESERVATION_READY = 'reservation_ready', 'Reservation Ready'
        MEMBERSHIP_EXPIRY = 'membership_expiry', 'Membership Expiring'
        FINE_ALERT = 'fine_alert', 'Fine Alert'
        RENTAL_APPROVED = 'rental_approved', 'Rental Approved'
        SYSTEM = 'system', 'System Message'
        WELCOME = 'welcome', 'Welcome'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications'
    )
    notification_type = models.CharField(
        max_length=20, choices=NotificationType.choices
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    action_url = models.CharField(max_length=500, blank=True)
    icon = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} → {self.user.get_full_name()}"


class NotificationPreference(models.Model):
    """User's notification preferences."""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='notification_preferences'
    )
    email_rental_due = models.BooleanField(default=True)
    email_overdue = models.BooleanField(default=True)
    email_reservation = models.BooleanField(default=True)
    email_membership = models.BooleanField(default=True)
    in_app_enabled = models.BooleanField(default=True)
    reminder_days_before_due = models.PositiveIntegerField(default=3)

    def __str__(self):
        return f"Preferences: {self.user.get_full_name()}"
