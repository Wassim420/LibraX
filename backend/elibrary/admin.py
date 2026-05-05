from django.contrib import admin
from .models import ReadingSession, Bookmark, DownloadLog, ReadingList


@admin.register(ReadingSession)
class ReadingSessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'digital_book', 'progress_percent', 'is_completed', 'last_read_at')
    list_filter = ('is_completed',)
    search_fields = ('user__username', 'digital_book__book__title')


@admin.register(DownloadLog)
class DownloadLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'digital_book', 'downloaded_at', 'ip_address')
    date_hierarchy = 'downloaded_at'


@admin.register(ReadingList)
class ReadingListAdmin(admin.ModelAdmin):
    list_display = ('user', 'book', 'added_at')
