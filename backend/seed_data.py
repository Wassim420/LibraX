import os
import django
from django.utils import timezone
from datetime import timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from memberships.models import MembershipPlan
from catalog.models import Book, Author, Genre, Publisher, BookSeries
from branches.models import Branch
from inventory.models import BookCopy

def run_seed():
    print("Seeding database...")

    # 1. Create Membership Plans
    print("Creating Membership Plans...")
    plans = [
        {
            'name': 'Gold',
            'tier': 'gold',
            'price_monthly': 9.99,
            'price_yearly': 99.90,
            'rental_days_bonus': 7,
            'max_physical_rentals': 3,
            'max_digital_reads': 10,
            'color': '#fbbf24',
            'description': 'Gold access including NYT Best Sellers and Dune.'
        },
        {
            'name': 'Platinum',
            'tier': 'platinum',
            'price_monthly': 19.99,
            'price_yearly': 199.90,
            'rental_days_bonus': 14,
            'max_physical_rentals': 5,
            'max_digital_reads': 20,
            'color': '#94a3b8',
            'description': 'Platinum access including Orwell and Lovecraft.'
        },
        {
            'name': 'Black',
            'tier': 'black',
            'price_monthly': 39.99,
            'price_yearly': 399.90,
            'rental_days_bonus': 30,
            'max_physical_rentals': 10,
            'max_digital_reads': 0, # Unlimited
            'color': '#0f172a',
            'description': 'Ultimate access including A Song of Ice and Fire.'
        }
    ]
    for plan_data in plans:
        MembershipPlan.objects.get_or_create(tier=plan_data['tier'], defaults=plan_data)

    # 2. Create Branch
    branch, _ = Branch.objects.get_or_create(
        code='MAIN-01',
        defaults={'name': 'Main Library', 'city': 'Casablanca', 'is_active': True}
    )

    # 3. Create Authors & Genres
    print("Creating Authors and Genres...")
    authors_data = [
        'George R.R. Martin', 'Frank Herbert', 'George Orwell', 'H.P. Lovecraft',
        'Rebecca Yarros', 'Andy Weir', 'Matt Haig', 'Bonnie Garmus', 'Colleen Hoover'
    ]
    authors = {}
    for name in authors_data:
        authors[name], _ = Author.objects.get_or_create(name=name)

    genres_data = ['Fantasy', 'Science Fiction', 'Dystopian', 'Horror', 'Fiction', 'Romance']
    genres = {}
    for name in genres_data:
        genres[name], _ = Genre.objects.get_or_create(name=name)

    # 4. Create Books (A Song of Ice and Fire -> Black)
    print("Creating A Song of Ice and Fire (Black Tier)...")
    asoiaf_series, _ = BookSeries.objects.get_or_create(name="A Song of Ice and Fire")
    asoiaf_titles = [
        "A Game of Thrones", "A Clash of Kings", "A Storm of Swords", 
        "A Feast for Crows", "A Dance with Dragons"
    ]
    for i, title in enumerate(asoiaf_titles):
        book, _ = Book.objects.get_or_create(
            title=title,
            defaults={
                'minimum_tier': 'black', 'series': asoiaf_series, 'series_order': i+1,
                'description': f'Book {i+1} of A Song of Ice and Fire.'
            }
        )
        book.authors.add(authors['George R.R. Martin'])
        book.genres.add(genres['Fantasy'])
        BookCopy.objects.get_or_create(book=book, branch=branch, shelf_location='FANT-1')

    # 5. Create Books (Orwell & Lovecraft -> Platinum)
    print("Creating Orwell & Lovecraft (Platinum Tier)...")
    orwell_titles = ["1984", "Animal Farm", "Homage to Catalonia", "Down and Out in Paris and London", "The Road to Wigan Pier", "Keep the Aspidistra Flying", "Coming Up for Air", "Burmese Days", "A Clergyman's Daughter", "Shooting an Elephant"]
    for title in orwell_titles:
        book, _ = Book.objects.get_or_create(
            title=title, defaults={'minimum_tier': 'platinum', 'description': f'A classic by George Orwell.'}
        )
        book.authors.add(authors['George Orwell'])
        book.genres.add(genres['Dystopian'], genres['Fiction'])
        BookCopy.objects.get_or_create(book=book, branch=branch, shelf_location='DYST-1')

    lovecraft_titles = ["The Call of Cthulhu", "At the Mountains of Madness", "The Shadow over Innsmouth", "The Dunwich Horror", "The Colour Out of Space", "The Whisperer in Darkness", "The Shadow Out of Time", "The Haunter of the Dark", "The Rats in the Walls", "Dagon"]
    for title in lovecraft_titles:
        book, _ = Book.objects.get_or_create(
            title=title, defaults={'minimum_tier': 'platinum', 'description': f'A cosmic horror story by Lovecraft.'}
        )
        book.authors.add(authors['H.P. Lovecraft'])
        book.genres.add(genres['Horror'])
        BookCopy.objects.get_or_create(book=book, branch=branch, shelf_location='HORR-1')

    # 6. Create Books (Dune & NYT Best Sellers -> Gold)
    print("Creating Dune and NYT Best Sellers (Gold Tier)...")
    dune_series, _ = BookSeries.objects.get_or_create(name="Dune")
    dune_titles = ["Dune", "Dune Messiah", "Children of Dune", "God Emperor of Dune"]
    for i, title in enumerate(dune_titles):
        book, _ = Book.objects.get_or_create(
            title=title, defaults={'minimum_tier': 'gold', 'series': dune_series, 'series_order': i+1}
        )
        book.authors.add(authors['Frank Herbert'])
        book.genres.add(genres['Science Fiction'])
        BookCopy.objects.get_or_create(book=book, branch=branch, shelf_location='SCIFI-1')

    nyt_books = [
        ("Fourth Wing", "Rebecca Yarros", "Fantasy"),
        ("Project Hail Mary", "Andy Weir", "Science Fiction"),
        ("The Midnight Library", "Matt Haig", "Fiction"),
        ("Lessons in Chemistry", "Bonnie Garmus", "Fiction"),
        ("It Ends with Us", "Colleen Hoover", "Romance")
    ]
    for title, author_name, genre_name in nyt_books:
        book, _ = Book.objects.get_or_create(
            title=title, defaults={'minimum_tier': 'gold', 'is_featured': True}
        )
        book.authors.add(authors[author_name])
        book.genres.add(genres[genre_name])
        BookCopy.objects.get_or_create(book=book, branch=branch, shelf_location='NYT-1')

    print("Database seeding completed successfully!")

if __name__ == '__main__':
    run_seed()
