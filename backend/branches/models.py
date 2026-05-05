from django.db import models
from django.conf import settings


class Branch(models.Model):
    """Physical library branch."""
    name = models.CharField(max_length=250, verbose_name='Branch Name')
    code = models.CharField(max_length=10, unique=True, verbose_name='Branch Code')
    address = models.TextField(verbose_name='Address')
    city = models.CharField(max_length=100, verbose_name='City')
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    opening_hours = models.JSONField(
        default=dict, blank=True,
        help_text='{"Mon": "09:00-18:00", "Tue": "09:00-18:00", ...}'
    )
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='branches/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    admin = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='administered_branches'
    )
    staff = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name='working_branches', blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Branch'
        verbose_name_plural = 'Branches'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"

    @property
    def total_books(self):
        return self.book_copies.count()

    @property
    def available_books(self):
        return self.book_copies.filter(status='available').count()

    @property
    def staff_count(self):
        return self.staff.count()


class InterBranchTransfer(models.Model):
    """Track book transfers between branches."""

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        IN_TRANSIT = 'in_transit', 'In Transit'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    from_branch = models.ForeignKey(
        Branch, on_delete=models.CASCADE, related_name='outgoing_transfers'
    )
    to_branch = models.ForeignKey(
        Branch, on_delete=models.CASCADE, related_name='incoming_transfers'
    )
    book_copy = models.ForeignKey(
        'inventory.BookCopy', on_delete=models.CASCADE, related_name='transfers'
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='transfer_requests'
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )
    notes = models.TextField(blank=True)
    requested_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-requested_at']

    def __str__(self):
        return f"Transfer #{self.pk}: {self.from_branch.code} → {self.to_branch.code}"
