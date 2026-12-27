import requests
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from catalog.models import Book


class Command(BaseCommand):
    help = 'Download missing book covers from Open Library.'

    def handle(self, *args, **options):
        for book in Book.objects.all():
            if book.cover_image:
                continue
            try:
                self.fetch_cover(book)
            except requests.RequestException as error:
                self.stderr.write(f'{book.title}: {error}')

    def fetch_cover(self, book):
        search = requests.get(
            'https://openlibrary.org/search.json',
            params={'title': book.title, 'fields': 'cover_i', 'limit': 1}, timeout=10,
        )
        search.raise_for_status()
        docs = search.json().get('docs')
        if not docs or not docs[0].get('cover_i'):
            self.stdout.write(f'{book.title}: no cover found')
            return
        image = requests.get(
            f"https://covers.openlibrary.org/b/id/{docs[0]['cover_i']}-L.jpg", timeout=10
        )
        image.raise_for_status()
        book.cover_image.save(f'{book.slug}.jpg', ContentFile(image.content))
        self.stdout.write(self.style.SUCCESS(f'{book.title}: cover saved'))
