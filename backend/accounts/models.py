import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser, Group, Permission
from django.utils import timezone


class CustomUser(AbstractUser):
    """Extended user model with role-based access control."""

    class Role(models.TextChoices):
        SUPER_ADMIN = 'super_admin', 'Super Admin'
        LIBRARY_ADMIN = 'library_admin', 'Library Admin'
        LIBRARIAN = 'librarian', 'Librarian'
        MEMBER = 'member', 'Member'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.MEMBER,
        verbose_name='Role',
    )
    phone = models.CharField(max_length=20, blank=True, verbose_name='Phone Number')
    address = models.TextField(blank=True, verbose_name='Address')
    photo = models.ImageField(upload_to='profiles/', blank=True, null=True, verbose_name='Profile Photo')
    date_of_birth = models.DateField(null=True, blank=True, verbose_name='Date of Birth')
    bio = models.TextField(blank=True, verbose_name='Biography')
    library_id = models.CharField(
        max_length=20, unique=True, blank=True, null=True,
        verbose_name='Library ID',
        help_text='Auto-generated unique library identifier',
    )
    email_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    groups = models.ManyToManyField(
        Group,
        related_name='customuser_groups',
        related_query_name='customuser',
        blank=True,
        verbose_name='groups',
    )
    user_permissions = models.ManyToManyField(
        Permission,
        related_name='customuser_permissions',
        related_query_name='customuser',
        blank=True,
        verbose_name='user permissions',
    )

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-date_joined']

    def __str__(self):
        return f"{self.get_full_name()} ({self.library_id or self.username})"

    def save(self, *args, **kwargs):
        if not self.library_id:
            prefix = {
                'super_admin': 'SA',
                'library_admin': 'LA',
                'librarian': 'LB',
                'member': 'MB',
            }.get(self.role, 'MB')
            self.library_id = f"{prefix}-{uuid.uuid4().hex[:6].upper()}"
        super().save(*args, **kwargs)

    @property
    def is_super_admin(self):
        return self.role == self.Role.SUPER_ADMIN

    @property
    def is_library_admin(self):
        return self.role == self.Role.LIBRARY_ADMIN

    @property
    def is_librarian(self):
        return self.role == self.Role.LIBRARIAN

    @property
    def is_member(self):
        return self.role == self.Role.MEMBER

    @property
    def is_staff_user(self):
        return self.role in [self.Role.SUPER_ADMIN, self.Role.LIBRARY_ADMIN, self.Role.LIBRARIAN]

    @property
    def active_rentals_count(self):
        return self.rentals.filter(status__in=['active', 'overdue']).count()

    @property
    def total_fines(self):
        return self.rentals.aggregate(
            total=models.Sum('fine_amount')
        )['total'] or 0

    @property
    def active_membership(self):
        return self.memberships.filter(
            is_active=True,
            end_date__gte=timezone.now().date()
        ).first()


class Profile(models.Model):
    """Extended profile for reading preferences and stats."""
    user = models.OneToOneField(
        CustomUser, on_delete=models.CASCADE, related_name='profile'
    )
    favorite_genres = models.ManyToManyField(
        'catalog.Genre', blank=True, related_name='fans'
    )
    total_books_read = models.PositiveIntegerField(default=0)
    total_fines_paid = models.DecimalField(
        max_digits=10, decimal_places=2, default=0
    )
    preferred_language = models.CharField(max_length=50, default='French')
    reading_goal_monthly = models.PositiveIntegerField(
        default=0, help_text='Monthly reading goal (number of books)'
    )

    def __str__(self):
        return f"Profile: {self.user.get_full_name()}"


class ActivityLog(models.Model):
    """Audit trail for all user actions."""

    class ActionType(models.TextChoices):
        LOGIN = 'login', 'Login'
        LOGOUT = 'logout', 'Logout'
        RENTAL_CREATE = 'rental_create', 'Rental Created'
        RENTAL_RETURN = 'rental_return', 'Rental Returned'
        RENTAL_RENEW = 'rental_renew', 'Rental Renewed'
        BOOK_CREATE = 'book_create', 'Book Created'
        BOOK_UPDATE = 'book_update', 'Book Updated'
        MEMBER_CREATE = 'member_create', 'Member Created'
        PAYMENT = 'payment', 'Payment Made'
        RESERVATION = 'reservation', 'Reservation Made'

    user = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name='activity_logs'
    )
    action = models.CharField(max_length=30, choices=ActionType.choices)
    description = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Activity Log'
        verbose_name_plural = 'Activity Logs'

    def __str__(self):
        return f"{self.user} - {self.get_action_display()} - {self.created_at}"
