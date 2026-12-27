from django.core.management.base import BaseCommand
from django.db import transaction

from branches.models import Branch
from catalog.models import Author, Book, Genre
from inventory.models import BookCopy
from memberships.models import MembershipPlan

BRANCHES = [
    {'name': 'Tideview', 'code': 'TIDE', 'city': 'Tideview', 'address': '14 Pier Lane'},
    {'name': 'Lowell Hill', 'code': 'LOWL', 'city': 'Lowell Hill', 'address': '2 Park Crescent'},
    {'name': 'Northgate', 'code': 'NRTH', 'city': 'Northgate', 'address': '88 Gable Road'},
    {'name': 'Riverbend', 'code': 'RIVR', 'city': 'Riverbend', 'address': '21 Mill Stair'},
    {'name': 'Old Square', 'code': 'OLDS', 'city': 'Old Square', 'address': '5 Founders Sq.'},
]

PLANS = [
    {
        'name': 'Free',
        'tier': MembershipPlan.Tier.FREE,
        'price_monthly': 0.00,
        'price_yearly': 0.00,
        'max_physical_rentals': 1,
        'max_digital_reads': 2,
        'max_downloads_per_month': 0,
        'can_reserve': True,
        'priority_reservation': False,
        'description': 'For the curious browser.',
        'features': ['1 physical rental at a time', '2 digital loans / month', '7-day rental period', 'Branch reservations', 'Standard fine schedule'],
        'color': '#0f172a',
        'is_popular': False,
        'sort_order': 1
    },
    {
        'name': 'Silver',
        'tier': MembershipPlan.Tier.SILVER,
        'price_monthly': 6.00,
        'price_yearly': 60.00,
        'max_physical_rentals': 3,
        'max_digital_reads': 6,
        'max_downloads_per_month': 5,
        'can_reserve': True,
        'priority_reservation': False,
        'description': 'For the regular reader.',
        'features': ['3 physical rentals at a time', '6 digital loans / month', '14-day rental period', 'One free renewal', '25% off late fees', 'Inter-branch holds'],
        'color': '#475569',
        'is_popular': False,
        'sort_order': 2
    },
    {
        'name': 'Gold',
        'tier': MembershipPlan.Tier.GOLD,
        'price_monthly': 12.00,
        'price_yearly': 120.00,
        'max_physical_rentals': 6,
        'max_digital_reads': 0, # Unlimited
        'max_downloads_per_month': 15,
        'can_reserve': True,
        'priority_reservation': True,
        'description': 'For the working library.',
        'features': ['6 physical rentals at a time', 'Unlimited digital loans', '21-day rental period', 'Two free renewals', '50% off late fees', 'Priority holds & reservations', 'Curated monthly recommendations'],
        'color': '#6366f1',
        'is_popular': True,
        'sort_order': 3
    },
    {
        'name': 'Premium',
        'tier': MembershipPlan.Tier.PREMIUM,
        'price_monthly': 24.00,
        'price_yearly': 240.00,
        'max_physical_rentals': 12,
        'max_digital_reads': 0, # Unlimited
        'max_downloads_per_month': 50,
        'can_reserve': True,
        'priority_reservation': True,
        'description': 'For the serious collector.',
        'features': ['12 physical rentals at a time', 'Unlimited digital loans', '30-day rental period', 'Unlimited renewals', 'Late fees waived', 'First-access to new acquisitions', 'Personal librarian consultation', 'Inter-branch courier delivery'],
        'color': '#0f172a',
        'is_popular': False,
        'sort_order': 4
    }
]

# (title, author, genre)
BOOKS = [
    ('Pride and Prejudice', 'Jane Austen', 'Classics'),
    ('Emma', 'Jane Austen', 'Classics'),
    ('Great Expectations', 'Charles Dickens', 'Classics'),
    ('Moby-Dick', 'Herman Melville', 'Adventure'),
    ('Treasure Island', 'Robert Louis Stevenson', 'Adventure'),
    ('The Count of Monte Cristo', 'Alexandre Dumas', 'Adventure'),
    ('Frankenstein', 'Mary Shelley', 'Gothic'),
    ('Dracula', 'Bram Stoker', 'Gothic'),
    ('Jane Eyre', 'Charlotte Brontë', 'Gothic'),
    ('The Time Machine', 'H. G. Wells', 'Science Fiction'),
    ('The War of the Worlds', 'H. G. Wells', 'Science Fiction'),
    ('Twenty Thousand Leagues Under the Seas', 'Jules Verne', 'Science Fiction'),
]


class Command(BaseCommand):
    help = 'Add demo branches, membership plans and books. Never changes existing records.'

    @transaction.atomic
    def handle(self, *args, **options):
        for data in BRANCHES:
            Branch.objects.get_or_create(code=data['code'], defaults=data)
        for data in PLANS:
            MembershipPlan.objects.get_or_create(tier=data['tier'], defaults=data)

        branches = list(Branch.objects.filter(is_active=True))
        created_count = 0
        for i, (title, author_name, genre_name) in enumerate(BOOKS):
            if Book.objects.filter(title=title).exists():
                continue
            author = (
                Author.objects.filter(name=author_name).first()
                or Author.objects.create(name=author_name)
            )
            genre, _ = Genre.objects.get_or_create(name=genre_name)
            book = Book.objects.create(title=title, language='en')
            book.authors.add(author)
            book.genres.add(genre)
            for offset in range(2):
                BookCopy.objects.create(book=book, branch=branches[(i + offset) % len(branches)])
            created_count += 1
        self.stdout.write(self.style.SUCCESS(f'Demo data ready ({created_count} books added).'))
