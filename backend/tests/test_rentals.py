from decimal import Decimal
from io import StringIO

from django.core.management import call_command
from django.urls import reverse

from catalog.models import Book
from notifications.models import Notification
from payments.models import Payment
from rentals.models import Rental
from tests.base import LibraXTestCase


class RentalTests(LibraXTestCase):
    def return_book(self, rental, fee='0'):
        self.client.force_login(self.librarian)
        self.client.post(
            reverse('rentals:return', args=[rental.pk]),
            {'return_condition': 'good', 'damage_fee': fee},
        )
        rental.refresh_from_db()

    def test_late_return_is_fined_and_can_be_paid(self):
        rental = self.rent(-10)
        self.return_book(rental, fee='20')
        # 10 days late, 1 grace day, 5 MAD a day, plus 20 MAD damage
        self.assertEqual(rental.fine_amount, Decimal('65.00'))
        self.assertFalse(rental.fine_paid)
        payment = Payment.objects.get(related_rental=rental)
        self.assertEqual((payment.amount, payment.status), (Decimal('65.00'), 'pending'))

        self.client.force_login(self.member)
        self.client.post(reverse('payments:pay_fine', args=[payment.pk]))
        rental.refresh_from_db()
        self.assertTrue(rental.fine_paid)

    def test_fine_paid_before_return_is_not_charged_twice(self):
        rental = self.rent(-10)
        Payment.objects.create(
            user=self.member, related_rental=rental, payment_type='fine',
            amount=45, status='completed',
        )
        self.return_book(rental)
        self.assertTrue(rental.fine_paid)
        self.assertFalse(Payment.objects.filter(status='pending').exists())

    def test_on_time_return_is_free(self):
        rental = self.rent(3)
        self.return_book(rental)
        self.assertEqual(rental.fine_amount, 0)
        self.assertFalse(Payment.objects.exists())

    def test_pending_request_never_accrues_a_fine(self):
        self.assertEqual(self.rent(-10, status='pending').calculate_fine(), 0)

    def test_member_cannot_renew_someone_elses_rental(self):
        rental = self.rent(5)
        self.client.force_login(self.other)
        response = self.client.post(reverse('rentals:renew', args=[rental.pk]))
        self.assertEqual(response.status_code, 403)
        rental.refresh_from_db()
        self.assertEqual(rental.renewals_count, 0)

    def test_member_renews_own_rental(self):
        rental = self.rent(5)
        self.client.force_login(self.member)
        response = self.client.post(reverse('rentals:renew', args=[rental.pk]))
        self.assertRedirects(response, reverse('rentals:my_rentals'))

    def test_my_rentals_page(self):
        self.rent(5)
        self.rent(5, status='pending')
        self.client.force_login(self.member)
        response = self.client.get(reverse('rentals:my_rentals'))
        self.assertContains(response, '2 left')
        self.assertContains(response, 'Awaiting approval')

    def test_request_then_approve(self):
        self.client.force_login(self.member)
        self.client.post(reverse('rentals:request', args=[self.copy.pk]))
        rental = Rental.objects.get()
        self.client.force_login(self.librarian)
        self.client.post(reverse('rentals:approve', args=[rental.pk]))
        rental.refresh_from_db()
        self.copy.refresh_from_db()
        self.assertEqual((rental.status, self.copy.status), ('active', 'rented'))

    def test_request_respects_membership_tier(self):
        Book.objects.filter(pk=self.book.pk).update(minimum_tier='gold')
        self.client.force_login(self.member)
        self.client.post(reverse('rentals:request', args=[self.copy.pk]))
        self.assertFalse(Rental.objects.exists())

    def test_update_overdue_command_is_idempotent(self):
        late, fine = self.rent(-1), self.rent(0)
        for _ in range(2):
            call_command('update_overdue', stdout=StringIO())
        late.refresh_from_db()
        fine.refresh_from_db()
        self.assertEqual((late.status, fine.status), ('overdue', 'active'))
        self.assertEqual(Notification.objects.filter(user=self.member).count(), 1)
