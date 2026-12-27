from django.core.management.base import BaseCommand
from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from notifications.models import Notification, NotificationPreference
from rentals.models import Rental


class Command(BaseCommand):
    help = 'Mark late rentals as overdue and notify their members. Run once a day.'

    def handle(self, *args, **options):
        late = Rental.objects.filter(
            status=Rental.Status.ACTIVE, due_date__lt=timezone.localdate()
        ).select_related('book_copy__book')
        muted = set(
            NotificationPreference.objects.filter(in_app_enabled=False)
            .values_list('user_id', flat=True)
        )
        count = 0
        for rental in late:
            with transaction.atomic():
                # Filter on status again so a return made meanwhile is not undone
                changed = Rental.objects.filter(
                    pk=rental.pk, status=Rental.Status.ACTIVE
                ).update(status=Rental.Status.OVERDUE)
                if not changed:
                    continue
                count += 1
                if rental.member_id not in muted:
                    title = rental.book_copy.book.title
                    Notification.objects.create(
                        user_id=rental.member_id,
                        notification_type=Notification.NotificationType.RENTAL_OVERDUE,
                        title='A book is overdue',
                        message=f'"{title}" was due on {rental.due_date}. Please return it.',
                        action_url=reverse('rentals:my_rentals'),
                    )
        self.stdout.write(self.style.SUCCESS(f'{count} rental(s) marked overdue.'))
