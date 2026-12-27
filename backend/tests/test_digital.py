from unittest.mock import patch

from django.core.files.base import ContentFile
from django.urls import reverse

from catalog.models import Book, DigitalBook
from tests.base import LibraXTestCase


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
