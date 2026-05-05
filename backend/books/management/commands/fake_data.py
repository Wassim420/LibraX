from django.core.management.base import BaseCommand
from faker import Faker
from books.models import Genre, Book
import random

class Command(BaseCommand):
    help = 'Génère des données fictives pour les livres'

    def handle(self, *args, **options):
        faker = Faker('fr_FR')

        genres = []
        for _ in range(5):
            name = faker.word().capitalize()
            slug = faker.slug()
            genre = Genre.objects.create(name=name, slug=slug)
            genres.append(genre)
            self.stdout.write(f'Genre créé : {name}')

        for i in range(8):
            Book.objects.create(
                title=faker.sentence(nb_words=4).replace('.', ''),
                author=faker.name(),
                description=faker.text(max_nb_chars=450),
                stock=faker.random_int(0, 100),
                genre=random.choice(genres)
            )
            self.stdout.write(f'Livre {i+1} créé avec succès')
