from datetime import datetime
from unittest.mock import patch

from django.urls import reverse
from django.utils import timezone

from payments.models import Payment
from tests.base import LibraXTestCase


class ReportTests(LibraXTestCase):
    def test_copies_are_not_counted_once_per_rental(self):
        for _ in range(3):
            self.rent(-20, status='returned')
        self.client.force_login(self.admin)
        branch = self.client.get(reverse('reports:branch_report')).context['branches'][0]
        self.assertEqual((branch.total_copies, branch.rental_count), (1, 3))

    def test_revenue_uses_whole_calendar_months(self):
        for day, amount in [(datetime(2026, 9, 1, 12), 10), (datetime(2026, 9, 30, 12), 5)]:
            Payment.objects.create(
                user=self.member, payment_type='membership', amount=amount,
                status='completed', completed_at=timezone.make_aware(day),
            )
        self.client.force_login(self.admin)
        with patch('reports.views.timezone.localdate', return_value=datetime(2026, 12, 27).date()):
            monthly = self.client.get(reverse('reports:revenue_report')).context['monthly']
        self.assertEqual(len({m['month'] for m in monthly}), 12)
        self.assertEqual({m['month']: m['total'] for m in monthly}['Sep 2026'], 15)
