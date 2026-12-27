import re
from datetime import datetime, timedelta
from decimal import Decimal
from io import StringIO
from unittest.mock import patch

from django.core.files.base import ContentFile
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import CustomUser
from branches.models import Branch
from catalog.models import Book, DigitalBook, Genre
from inventory.models import BookCopy
from memberships.models import Membership, MembershipPlan
from notifications.models import Notification
from payments.models import Payment
from rentals.models import Rental
from reservations.models import Reservation
from reviews.models import Review

PASSWORD = 'correct-horse-9'


class LibraXTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.today = timezone.localdate()
        cls.member = cls.make_user('member', 'member')
        cls.other = cls.make_user('other', 'member')
        cls.librarian = cls.make_user('librarian', 'librarian')
        cls.admin = cls.make_user('admin', 'library_admin')
        cls.super_admin = cls.make_user('boss', 'super_admin')
        cls.branch = Branch.objects.create(name='Main', code='MAIN', address='x', city='Rabat')
        cls.book = Book.objects.create(title='Dune')
        cls.copy = BookCopy.objects.create(book=cls.book, branch=cls.branch)
        cls.plan = MembershipPlan.objects.create(
            name='Silver', tier='silver', max_physical_rentals=3, max_downloads_per_month=1
        )
        Membership.objects.create(
            user=cls.member, plan=cls.plan,
            start_date=cls.today, end_date=cls.today + timedelta(days=30),
        )

    @staticmethod
    def make_user(name, role):
        return CustomUser.objects.create_user(
            name, f'{name}@example.com', PASSWORD, role=role, first_name=name
        )

    def rent(self, due_in, **kwargs):
        defaults = {'member': self.member, 'book_copy': self.copy, 'status': 'active'}
        return Rental.objects.create(
            due_date=self.today + timedelta(days=due_in), **(defaults | kwargs)
        )


class AuthTests(LibraXTestCase):
    def login(self, username, next_url=''):
        url = reverse('accounts:login') + (f'?next={next_url}' if next_url else '')
        return self.client.post(url, {'username': username, 'password': PASSWORD})

    def test_login_ignores_external_next(self):
        for target in ('https://evil.example', '//evil.example'):
            self.assertRedirects(self.login('member', target), reverse('accounts:profile'))
            self.client.post(reverse('accounts:logout'))

    def test_login_follows_local_next(self):
        self.assertRedirects(self.login('member', '/rentals/my/'), '/rentals/my/')

    def test_login_with_email(self):
        self.assertRedirects(self.login('member@example.com'), reverse('accounts:profile'))

    def test_ambiguous_email_is_refused(self):
        CustomUser.objects.create_user('twin', 'member@example.com', PASSWORD)
        self.assertEqual(self.login('member@example.com').status_code, 200)

    def test_inactive_user_cannot_use_email_login(self):
        CustomUser.objects.filter(pk=self.member.pk).update(is_active=False)
        self.assertEqual(self.login('member@example.com').status_code, 200)

    def test_failed_login_shows_an_error(self):
        response = self.client.post(
            reverse('accounts:login'), {'username': 'member', 'password': 'nope'}
        )
        self.assertContains(response, 'role="alert"')

    def test_librarian_lands_on_a_page_they_can_open(self):
        self.assertRedirects(self.login('librarian'), reverse('rentals:list'))

    def test_registration_logs_in_and_rejects_duplicate_email(self):
        data = {
            'username': 'new', 'email': 'new@example.com', 'first_name': 'N',
            'last_name': 'U', 'password1': PASSWORD, 'password2': PASSWORD,
        }
        self.assertRedirects(
            self.client.post(reverse('accounts:register'), data), reverse('accounts:profile')
        )
        self.client.post(reverse('accounts:logout'))
        data.update(username='new2', email='NEW@example.com')
        self.assertContains(
            self.client.post(reverse('accounts:register'), data), 'already exists'
        )

    def test_register_page_sends_every_required_field(self):
        response = self.client.get(reverse('accounts:register'))
        sent = set(re.findall(r'<input[^>]* name="(\w+)"', response.content.decode()))
        required = {n for n, f in response.context['form'].fields.items() if f.required}
        self.assertLessEqual(required, sent)

    def test_admin_cannot_deactivate_super_admin_or_self(self):
        self.client.force_login(self.admin)
        for user in (self.super_admin, self.admin):
            self.client.post(reverse('accounts:toggle_member', args=[user.pk]))
            user.refresh_from_db()
            self.assertTrue(user.is_active)

    def test_admin_can_deactivate_member(self):
        self.client.force_login(self.admin)
        self.client.post(reverse('accounts:toggle_member', args=[self.member.pk]))
        self.member.refresh_from_db()
        self.assertFalse(self.member.is_active)

    def test_state_changes_reject_get(self):
        self.client.force_login(self.super_admin)
        for name, pk in [
            ('accounts:toggle_member', self.member.pk), ('rentals:approve', 1),
            ('payments:create_fine', 1), ('reservations:fulfill', 1),
            ('reviews:toggle_approval', 1), ('elibrary:toggle_reading_list', self.book.pk),
        ]:
            with self.subTest(name):
                self.assertEqual(self.client.get(reverse(name, args=[pk])).status_code, 405)
        self.assertEqual(self.client.get(reverse('accounts:logout')).status_code, 405)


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


class CatalogTests(LibraXTestCase):
    def test_bad_filters_do_not_crash(self):
        response = self.client.get(reverse('catalog:browse'), {'sort': 'bogus', 'genre': 'abc'})
        self.assertEqual(response.status_code, 200)
        self.client.force_login(self.admin)
        for name, params in [
            ('inventory:list', {'branch': 'x'}),
            ('reports:rental_report', {'period': 'x'}),
            ('reports:chart_data', {'days': 'x'}),
        ]:
            with self.subTest(name):
                self.assertEqual(self.client.get(reverse(name), params).status_code, 200)

    def test_pagination_keeps_filters(self):
        genre = Genre.objects.create(name='SF')
        for i in range(13):
            Book.objects.create(title=f'Book {i}').genres.add(genre)
        response = self.client.get(reverse('catalog:browse'), {'genre': genre.pk})
        self.assertContains(response, '13 titles available')
        self.assertContains(response, f'?genre={genre.pk}&amp;page=2')

    def test_rating_follows_deleted_and_rejected_reviews(self):
        review = Review.objects.create(user=self.member, book=self.book, rating=5)
        Review.objects.create(user=self.other, book=self.book, rating=2)
        review.delete()
        self.book.refresh_from_db()
        self.assertEqual((self.book.average_rating, self.book.total_ratings), (2, 1))
        Review.objects.get().delete()
        self.book.refresh_from_db()
        self.assertEqual((self.book.average_rating, self.book.total_ratings), (0, 0))

    def test_book_with_reviews_can_be_deleted(self):
        Review.objects.create(user=self.member, book=self.book, rating=5)
        self.book.delete()
        self.assertFalse(Review.objects.exists())

    def test_can_reserve_again_after_cancelling(self):
        self.client.force_login(self.member)
        url = reverse('reservations:reserve', args=[self.book.pk])
        self.client.post(url)
        self.client.post(reverse('reservations:cancel', args=[Reservation.objects.get().pk]))
        self.assertRedirects(self.client.post(url), reverse('reservations:my_reservations'))
        self.assertEqual(Reservation.objects.get().status, 'waiting')


class DigitalTests(LibraXTestCase):
    def setUp(self):
        self.ebook = DigitalBook.objects.create(
            book=self.book, file='ebooks/test.pdf', file_format='pdf', file_size=1
        )
        self.url = reverse('elibrary:download', args=[self.book.pk])
        patcher = patch(
            'django.db.models.fields.files.FieldFile.open',
            side_effect=lambda mode: ContentFile(b'x'),
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_download_needs_a_membership_that_includes_it(self):
        self.client.force_login(self.other)
        self.assertRedirects(self.client.get(self.url), reverse('memberships:plans'))

    def test_download_quota(self):
        self.client.force_login(self.member)
        self.assertEqual(self.client.get(self.url).status_code, 200)
        self.assertRedirects(self.client.get(self.url), reverse('elibrary:home'))

    def test_tier_is_enforced_for_reading_and_downloading(self):
        Book.objects.filter(pk=self.book.pk).update(minimum_tier='gold')
        self.client.force_login(self.member)
        for url in (self.url, reverse('elibrary:read', args=[self.book.pk])):
            self.assertRedirects(self.client.get(url), self.book.get_absolute_url())

    @patch('digital.api_clients.BaseAPIClient.fetch')
    def test_external_text_is_escaped(self, fetch):
        fetch.return_value = {'volumeInfo': {
            'title': 'T', 'authors': ['</script><script>alert(1)</script>'],
            'description': '<b>Good</b><script>alert(2)</script>',
        }}
        self.client.force_login(self.member)
        response = self.client.get(reverse('digital:detail', args=['google', 'abc']))
        self.assertContains(response, 'Good')
        self.assertNotContains(response, '<script>alert')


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
