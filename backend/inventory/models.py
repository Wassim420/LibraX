import uuid
from django.db import models
from django.conf import settings


class BookCopy(models.Model):
    """Individual physical copy of a book at a specific branch."""

    class Condition(models.TextChoices):
        NEW = 'new', 'New'
        GOOD = 'good', 'Good'
        FAIR = 'fair', 'Fair'
        POOR = 'poor', 'Poor'
        DAMAGED = 'damaged', 'Damaged'
        LOST = 'lost', 'Lost'

    class Status(models.TextChoices):
        AVAILABLE = 'available', 'Available'
        RENTED = 'rented', 'Rented'
        RESERVED = 'reserved', 'Reserved'
        IN_TRANSIT = 'in_transit', 'In Transit'
        MAINTENANCE = 'maintenance', 'Maintenance'
        RETIRED = 'retired', 'Retired'

    book = models.ForeignKey(
        'catalog.Book', on_delete=models.CASCADE, related_name='copies'
    )
    branch = models.ForeignKey(
        'branches.Branch', on_delete=models.CASCADE, related_name='book_copies'
    )
    barcode = models.CharField(max_length=50, unique=True, blank=True)
    shelf_location = models.CharField(
        max_length=50, blank=True, help_text='e.g., A3-S2 (Aisle 3, Shelf 2)'
    )
    condition = models.CharField(
        max_length=10, choices=Condition.choices, default=Condition.NEW
    )
    status = models.CharField(
        max_length=15, choices=Status.choices, default=Status.AVAILABLE
    )
    acquisition_date = models.DateField(auto_now_add=True)
    acquisition_price = models.DecimalField(
        max_digits=8, decimal_places=2, null=True, blank=True
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Book Copy'
        verbose_name_plural = 'Book Copies'
        ordering = ['book__title', 'branch__name']

    def __str__(self):
        return f"{self.book.title} [{self.barcode}] @ {self.branch.code}"

    def save(self, *args, **kwargs):
        if not self.barcode:
            self.barcode = f"BC-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    @property
    def is_available(self):
        return self.status == self.Status.AVAILABLE


class InventoryAudit(models.Model):
    """Track inventory changes for audit purposes."""

    class ActionType(models.TextChoices):
        ADDED = 'added', 'Added'
        REMOVED = 'removed', 'Removed'
        STATUS_CHANGE = 'status_change', 'Status Changed'
        CONDITION_CHANGE = 'condition_change', 'Condition Changed'
        TRANSFERRED = 'transferred', 'Transferred'

    book_copy = models.ForeignKey(
        BookCopy, on_delete=models.CASCADE, related_name='audit_logs'
    )
    action = models.CharField(max_length=20, choices=ActionType.choices)
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    old_value = models.CharField(max_length=100, blank=True)
    new_value = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_action_display()}: {self.book_copy}"
