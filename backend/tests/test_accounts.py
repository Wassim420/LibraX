import re

from django.urls import reverse

from accounts.models import CustomUser
from tests.base import PASSWORD, LibraXTestCase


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
