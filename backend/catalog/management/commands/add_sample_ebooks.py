from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from catalog.models import Book, DigitalBook

SAMPLE_TEXT = (
    'Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor '
    'incididunt ut labore et dolore magna aliqua.\n'
) * 100


class Command(BaseCommand):
    help = 'Attach placeholder e-books to a third of the catalog, for development only.'

    def handle(self, *args, **options):
        books = Book.objects.filter(digital_version__isnull=True).order_by('?')
        selected = list(books[:Book.objects.count() // 3])
        for book in selected:
            content = SAMPLE_TEXT.encode()
            digital = DigitalBook(book=book, file_format='txt', file_size=len(content))
            digital.file.save(f'{book.slug}.txt', ContentFile(content))
            Book.objects.filter(pk=book.pk).update(format_type=Book.FormatType.BOTH)
        self.stdout.write(self.style.SUCCESS(f'{len(selected)} sample e-books added.'))
