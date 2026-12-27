from io import StringIO

from django.core.management import call_command

from branches.models import Branch
from catalog.models import Book
from inventory.models import BookCopy
from tests.base import LibraXTestCase


class SeedDemoTests(LibraXTestCase):
    def test_seed_is_repeatable_and_keeps_existing_data(self):
        call_command('seed_demo', stdout=StringIO())
        counts = Branch.objects.count(), Book.objects.count(), BookCopy.objects.count()
        call_command('seed_demo', stdout=StringIO())
        self.assertEqual(
            counts, (Branch.objects.count(), Book.objects.count(), BookCopy.objects.count())
        )
        self.assertTrue(Branch.objects.filter(pk=self.branch.pk).exists())
        self.plan.refresh_from_db()
        self.assertEqual(self.plan.max_physical_rentals, 3)
