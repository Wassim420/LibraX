from django.contrib import admin
from .models import Author, Publisher, Genre, BookSeries, Book, DigitalBook


class DigitalBookInline(admin.StackedInline):
    model = DigitalBook
    extra = 0
    can_delete = True


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('name', 'nationality', 'book_count', 'created_at')
    search_fields = ('name', 'nationality')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Publisher)
class PublisherAdmin(admin.ModelAdmin):
    list_display = ('name', 'website', 'created_at')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ('name', 'book_count', 'color', 'parent')
    list_filter = ('parent',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(BookSeries)
class BookSeriesAdmin(admin.ModelAdmin):
    list_display = ('name', 'book_count')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    inlines = [DigitalBookInline]
    list_display = ('title', 'authors_display', 'format_type', 'language', 'average_rating', 'is_active', 'created_at')
    list_filter = ('format_type', 'language', 'is_active', 'is_featured', 'genres')
    search_fields = ('title', 'isbn', 'authors__name')
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ('authors', 'genres')
    date_hierarchy = 'created_at'
    readonly_fields = ('average_rating', 'total_ratings')
