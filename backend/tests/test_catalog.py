from django.urls import reverse

from catalog.models import Book, Genre
from reservations.models import Reservation
from reviews.models import Review
from tests.base import LibraXTestCase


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
