from django.db import models
from django.conf import settings
from django.utils import timezone


class MembershipPlan(models.Model):
    """Membership tier plans."""

    class Tier(models.TextChoices):
        FREE = 'free', 'Free'
        SILVER = 'silver', 'Silver'
        GOLD = 'gold', 'Gold'
        PLATINUM = 'platinum', 'Platinum'
        BLACK = 'black', 'Black'
        PREMIUM = 'premium', 'Premium'

    name = models.CharField(max_length=100)
    tier = models.CharField(max_length=10, choices=Tier.choices, unique=True)
    price_monthly = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    price_yearly = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    max_physical_rentals = models.PositiveIntegerField(
        default=0, help_text='Maximum concurrent physical rentals. 0 = none.'
    )
    max_digital_reads = models.PositiveIntegerField(
        default=0, help_text='Max digital books per month. 0 = unlimited.'
    )
    max_downloads_per_month = models.PositiveIntegerField(
        default=0, help_text='Max downloads per month. 0 = none.'
    )
    rental_days_bonus = models.PositiveIntegerField(
        default=0, help_text='Extra days added to standard rental deadlines'
    )
    can_reserve = models.BooleanField(default=False)
    priority_reservation = models.BooleanField(default=False)
    description = models.TextField(blank=True)
    features = models.JSONField(default=list, blank=True, help_text='List of feature strings')
    color = models.CharField(max_length=7, default='#6366f1')
    icon = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)
    is_popular = models.BooleanField(default=False, help_text='Highlight as popular choice')
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', 'price_monthly']
        verbose_name = 'Membership Plan'

    def __str__(self):
        return f"{self.name} ({self.get_tier_display()})"


class Membership(models.Model):
    """Active membership subscription."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='memberships'
    )
    plan = models.ForeignKey(
        MembershipPlan, on_delete=models.PROTECT, related_name='memberships'
    )
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=True)
    auto_renew = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.plan.name}"

    @property
    def is_expired(self):
        return timezone.now().date() > self.end_date

    @property
    def days_remaining(self):
        if self.is_expired:
            return 0
        return (self.end_date - timezone.now().date()).days

    def check_and_expire(self):
        if self.is_expired and self.is_active:
            self.is_active = False
            self.save()
