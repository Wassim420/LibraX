from django.db import models
from django.conf import settings
from django.utils import timezone
from decimal import Decimal


class RentalConfig(models.Model):
    """Configurable rental rules per branch or system-wide."""
    branch = models.OneToOneField(
        'branches.Branch', on_delete=models.CASCADE, null=True, blank=True,
        related_name='rental_config',
        help_text='Leave blank for system-wide default'
    )
    default_duration_days = models.PositiveIntegerField(default=14)
    max_renewals = models.PositiveIntegerField(default=2)
    fine_per_day = models.DecimalField(max_digits=6, decimal_places=2, default=5.00)
    max_active_rentals = models.PositiveIntegerField(default=5)
    grace_period_days = models.PositiveIntegerField(
        default=1, help_text='Days after due date before fines start'
    )

    class Meta:
        verbose_name = 'Rental Configuration'

    def __str__(self):
        if self.branch:
            return f"Config: {self.branch.name}"
        return "System Default Config"


class Rental(models.Model):
    """Physical book rental record."""

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending Approval'
        ACTIVE = 'active', 'Active'
        RETURNED = 'returned', 'Returned'
        OVERDUE = 'overdue', 'Overdue'
        CANCELLED = 'cancelled', 'Cancelled'

    member = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='rentals'
    )
    book_copy = models.ForeignKey(
        'inventory.BookCopy', on_delete=models.CASCADE, related_name='rentals'
    )
    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='issued_rentals'
    )
    rental_date = models.DateTimeField(auto_now_add=True)
    due_date = models.DateField()
    return_date = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=15, choices=Status.choices, default=Status.PENDING
    )
    renewals_count = models.PositiveIntegerField(default=0)
    fine_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    fine_paid = models.BooleanField(default=False)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-rental_date']
        verbose_name = 'Rental'
        verbose_name_plural = 'Rentals'

    def __str__(self):
        return f"Rental #{self.pk}: {self.book_copy.book.title} → {self.member.get_full_name()}"

    @property
    def is_overdue(self):
        # Only books that are actually out can be late (not pending or cancelled)
        if self.status not in [self.Status.ACTIVE, self.Status.OVERDUE]:
            return False
        return timezone.now().date() > self.due_date

    @property
    def days_overdue(self):
        if not self.is_overdue:
            return 0
        return (timezone.now().date() - self.due_date).days

    @property
    def days_remaining(self):
        if self.status == self.Status.RETURNED:
            return 0
        remaining = (self.due_date - timezone.now().date()).days
        return max(remaining, 0)

    def calculate_fine(self):
        """Calculate fine based on overdue days."""
        if not self.is_overdue:
            return Decimal('0.00')
        config = RentalConfig.objects.filter(
            branch=self.book_copy.branch
        ).first() or RentalConfig.objects.filter(branch=None).first()
        fine_per_day = config.fine_per_day if config else Decimal('5.00')
        grace = config.grace_period_days if config else 1
        overdue_days = max(self.days_overdue - grace, 0)
        return fine_per_day * overdue_days

    @property
    def current_fine(self):
        """Final fine once returned, otherwise what has built up so far."""
        if self.status == self.Status.RETURNED:
            return self.fine_amount
        return self.calculate_fine()

    @property
    def renewals_left(self):
        config = RentalConfig.objects.filter(
            branch=self.book_copy.branch
        ).first() or RentalConfig.objects.filter(branch=None).first()
        max_renewals = config.max_renewals if config else 2
        return max(max_renewals - self.renewals_count, 0)

    def can_renew(self):
        return (
            self.status == self.Status.ACTIVE and
            self.renewals_left > 0 and
            not self.is_overdue
        )


class RentalReturn(models.Model):
    """Return processing record with condition report."""

    class ReturnCondition(models.TextChoices):
        GOOD = 'good', 'Good'
        DAMAGED = 'damaged', 'Damaged'
        LOST = 'lost', 'Lost'

    rental = models.OneToOneField(
        Rental, on_delete=models.CASCADE, related_name='return_report'
    )
    processed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    return_condition = models.CharField(
        max_length=10, choices=ReturnCondition.choices, default=ReturnCondition.GOOD
    )
    damage_description = models.TextField(blank=True)
    damage_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    processed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Return: {self.rental}"


class RentalRenewal(models.Model):
    """Track each renewal of a rental."""
    rental = models.ForeignKey(
        Rental, on_delete=models.CASCADE, related_name='renewals'
    )
    previous_due_date = models.DateField()
    new_due_date = models.DateField()
    renewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    renewed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Renewal: {self.rental.pk} ({self.previous_due_date} → {self.new_due_date})"
