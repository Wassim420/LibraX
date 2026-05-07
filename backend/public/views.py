from django.shortcuts import render
from catalog.models import Book, Genre
from django.db.models import Count
import os
from django.conf import settings


def home_view(request):
    """Public landing page."""
    featured_books = Book.objects.filter(
        is_active=True, is_featured=True
    ).prefetch_related('authors', 'genres')[:8]

    if featured_books.count() < 4:
        featured_books = Book.objects.filter(
            is_active=True
        ).prefetch_related('authors', 'genres').order_by('-created_at')[:8]

    top_rated = Book.objects.filter(
        is_active=True, total_ratings__gt=0
    ).order_by('-average_rating')[:6]

    genres = Genre.objects.annotate(count=Count('books')).order_by('-count')[:8]

    context = {
        'featured_books': featured_books,
        'top_rated': top_rated,
        'genres': genres,
    }
    return render(request, 'public/home.html', context)


def about_view(request):
    return render(request, 'public/about.html')


