from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from accounts.models import CustomUser
from branches.models import Branch
from catalog.models import Book
from inventory.models import BookCopy
from memberships.models import Membership, MembershipPlan
from rentals.models import Rental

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
