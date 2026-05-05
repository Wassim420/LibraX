import uuid
from django.db import models
from django.conf import settings


class Payment(models.Model):
    """Payment record for memberships, fines, damages."""

    class PaymentType(models.TextChoices):
        MEMBERSHIP = 'membership', 'Membership'
        FINE = 'fine', 'Late Fine'
        DAMAGE = 'damage', 'Damage Fee'
        LOST = 'lost', 'Lost Book Fee'

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        COMPLETED = 'completed', 'Completed'
        FAILED = 'failed', 'Failed'
        REFUNDED = 'refunded', 'Refunded'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payments'
    )
    payment_type = models.CharField(max_length=15, choices=PaymentType.choices)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    reference = models.CharField(max_length=100, unique=True, blank=True)
    description = models.TextField(blank=True)
    related_rental = models.ForeignKey(
        'rentals.Rental', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='payments'
    )
    related_membership = models.ForeignKey(
        'memberships.Membership', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='payments'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Payment #{self.reference}: {self.amount} MAD ({self.get_status_display()})"

    def save(self, *args, **kwargs):
        if not self.reference:
            self.reference = f"PAY-{uuid.uuid4().hex[:10].upper()}"
        if self.status == self.Status.COMPLETED and not self.completed_at:
            from django.utils import timezone
            self.completed_at = timezone.now()
        super().save(*args, **kwargs)


class Invoice(models.Model):
    """Generated invoice for a payment."""
    payment = models.OneToOneField(
        Payment, on_delete=models.CASCADE, related_name='invoice'
    )
    invoice_number = models.CharField(max_length=50, unique=True, blank=True)
    pdf_file = models.FileField(upload_to='invoices/', null=True, blank=True)
    issued_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Invoice {self.invoice_number}"

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            self.invoice_number = f"INV-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)
