from django.db import models
from django.conf import settings

class DigitalBook(models.Model):
    # Local cache of API data to avoid repeated calls
    external_id = models.CharField(max_length=100)  # API-specific ID
    source_api = models.CharField(max_length=20)    # 'openlibrary' | 'google' | 'gutenberg'
    isbn = models.CharField(max_length=20, blank=True)
    title = models.CharField(max_length=500)
    authors = models.JSONField(default=list)
    subjects = models.JSONField(default=list)
    cover_url = models.URLField(blank=True, max_length=1000)
    page_count = models.IntegerField(null=True, blank=True)
    description = models.TextField(blank=True)
    language = models.CharField(max_length=10, default='en')
    has_full_text = models.BooleanField(default=False)
    read_url = models.URLField(blank=True, max_length=1000)
    cached_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('external_id', 'source_api')

    def __str__(self):
        return f"{self.title} ({self.source_api})"

class DigitalBookmark(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='digital_bookmarks')
    book = models.ForeignKey(DigitalBook, on_delete=models.CASCADE, related_name='bookmarks')
    added_at = models.DateTimeField(auto_now_add=True)
    last_read_at = models.DateTimeField(null=True, blank=True)
    reading_progress = models.FloatField(default=0.0)  # 0.0 to 1.0

    class Meta:
        unique_together = ('user', 'book')

    def __str__(self):
        return f"{self.user} bookmarked {self.book.title}"
