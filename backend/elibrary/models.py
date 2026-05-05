from django.db import models
from django.conf import settings
from datetime import timedelta


class ReadingSession(models.Model):
    """Tracks a user's reading progress for a digital book."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reading_sessions'
    )
    digital_book = models.ForeignKey(
        'catalog.DigitalBook', on_delete=models.CASCADE, related_name='reading_sessions'
    )
    started_at = models.DateTimeField(auto_now_add=True)
    last_read_at = models.DateTimeField(auto_now=True)
    progress_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    current_page = models.PositiveIntegerField(default=0)
    total_reading_time = models.DurationField(default=timedelta)
    is_completed = models.BooleanField(default=False)

    class Meta:
        unique_together = ('user', 'digital_book')
        ordering = ['-last_read_at']

    def __str__(self):
        return f"{self.user.get_full_name()} reading {self.digital_book.book.title} ({self.progress_percent}%)"


class Bookmark(models.Model):
    """User bookmark within a digital book."""
    session = models.ForeignKey(
        ReadingSession, on_delete=models.CASCADE, related_name='bookmarks'
    )
    page_number = models.PositiveIntegerField()
    title = models.CharField(max_length=200, blank=True)
    note = models.TextField(blank=True)
    color = models.CharField(max_length=20, default='yellow')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['page_number']

    def __str__(self):
        return f"Bookmark p.{self.page_number}: {self.title or 'Untitled'}"


class DownloadLog(models.Model):
    """Track digital book downloads."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='downloads'
    )
    digital_book = models.ForeignKey(
        'catalog.DigitalBook', on_delete=models.CASCADE, related_name='downloads'
    )
    downloaded_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        ordering = ['-downloaded_at']

    def __str__(self):
        return f"{self.user} downloaded {self.digital_book.book.title}"


class ReadingList(models.Model):
    """User's personal reading list (want to read)."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reading_lists'
    )
    book = models.ForeignKey(
        'catalog.Book', on_delete=models.CASCADE, related_name='in_reading_lists'
    )
    added_at = models.DateTimeField(auto_now_add=True)
    priority = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ('user', 'book')
        ordering = ['-priority', '-added_at']

    def __str__(self):
        return f"{self.user.get_full_name()}'s list: {self.book.title}"
