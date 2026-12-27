from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count, Avg
from django.core.paginator import Paginator
from django.http import JsonResponse

from .models import Book, Author, Genre, Publisher, BookSeries, DigitalBook
from .forms import BookForm, DigitalBookForm, AuthorForm, GenreForm, BookSearchForm
from accounts.decorators import staff_required, admin_required


# ─── Public Catalog Views ───────────────────────────────────────

def catalog_browse_view(request):
    """Public catalog browsing with search and filters."""
    form = BookSearchForm(request.GET)
    books = Book.objects.filter(is_active=True).prefetch_related('authors', 'genres')

    q = request.GET.get('q', '')
    selected_genres = [int(g) for g in request.GET.getlist('genre') if g.isdecimal()]
    language = request.GET.get('language', '')
    format_type = request.GET.get('format_type', '')
    availability = request.GET.get('availability', '')
    sort = request.GET.get('sort', '-created_at')

    if q:
        books = books.filter(
            Q(title__icontains=q) |
            Q(authors__name__icontains=q) |
            Q(isbn__icontains=q) |
            Q(description__icontains=q)
        ).distinct()
    if selected_genres:
        books = books.filter(genres__id__in=selected_genres).distinct()
    if language:
        books = books.filter(language=language)
    if format_type:
        books = books.filter(format_type=format_type)
    if availability == 'available':
        books = books.filter(copies__status='available').distinct()
    elif availability == 'digital':
        books = books.filter(format_type__in=['digital', 'both'])

    if sort not in dict(form.fields['sort'].choices):
        sort = '-created_at'
    books = books.order_by(sort, 'pk')

    paginator = Paginator(books, 12)
    page = request.GET.get('page', 1)
    books_page = paginator.get_page(page)

    genres = Genre.objects.annotate(count=Count('books')).order_by('-count')[:15]

    query = request.GET.copy()
    query.pop('page', None)

    context = {
        'books': books_page,
        'page_obj': books_page,
        'form': form,
        'selected_genres': selected_genres,
        'sort': sort,
        'query_string': query.urlencode(),
        'genres': genres,
        'total_results': paginator.count,
    }
    return render(request, 'catalog/browse.html', context)


def book_detail_view(request, slug):
    """Book detail page with reviews and availability."""
    book = get_object_or_404(Book.objects.prefetch_related('authors', 'genres', 'copies__branch'), slug=slug)
    reviews = book.reviews.filter(is_approved=True).select_related('user').order_by('-created_at')[:10]
    related_books = Book.objects.filter(
        genres__in=book.genres.all()
    ).exclude(pk=book.pk).distinct()[:6]

    available_copy = book.copies.filter(status='available').first()

    context = {
        'book': book,
        'reviews': reviews,
        'related_books': related_books,
        'can_access': book.can_user_access(request.user),
        'available_copy': available_copy,
    }
    return render(request, 'catalog/book_detail.html', context)


def author_list_view(request):
    """List all authors."""
    authors = Author.objects.annotate(book_count_val=Count('books')).order_by('name')
    paginator = Paginator(authors, 24)
    page = request.GET.get('page', 1)
    authors_page = paginator.get_page(page)
    return render(request, 'catalog/author_list.html', {'authors': authors_page})


def author_detail_view(request, slug):
    """Author detail page with all their books."""
    author = get_object_or_404(Author, slug=slug)
    books = author.books.filter(is_active=True)
    return render(request, 'catalog/author_detail.html', {'author': author, 'books': books})


def genre_list_view(request):
    """List all genres."""
    genres = Genre.objects.annotate(count=Count('books')).order_by('name')
    return render(request, 'catalog/genre_list.html', {'genres': genres})


# ─── Staff Catalog Management ───────────────────────────────────

@staff_required
def book_create_view(request):
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        digital_form = DigitalBookForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save()
            if book.has_digital and digital_form.is_valid():
                digital = digital_form.save(commit=False)
                digital.book = book
                digital.file_size = digital.file.size if digital.file else 0
                digital.save()
            messages.success(request, f'Book "{book.title}" created successfully!')
            return redirect('catalog:book_detail', slug=book.slug)
    else:
        form = BookForm()
        digital_form = DigitalBookForm()
    return render(request, 'catalog/book_form.html', {
        'form': form, 'digital_form': digital_form, 'action': 'Create'
    })


@staff_required
def book_edit_view(request, slug):
    book = get_object_or_404(Book, slug=slug)
    digital = getattr(book, 'digital_version', None)
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES, instance=book)
        digital_form = DigitalBookForm(request.POST, request.FILES, instance=digital)
        if form.is_valid():
            book = form.save()
            if book.has_digital and digital_form.is_valid():
                digital = digital_form.save(commit=False)
                digital.book = book
                if digital.file:
                    digital.file_size = digital.file.size
                digital.save()
            messages.success(request, f'Book "{book.title}" updated successfully!')
            return redirect('catalog:book_detail', slug=book.slug)
    else:
        form = BookForm(instance=book)
        digital_form = DigitalBookForm(instance=digital)
    return render(request, 'catalog/book_form.html', {
        'form': form, 'digital_form': digital_form, 'book': book, 'action': 'Edit'
    })


@admin_required
def book_delete_view(request, slug):
    book = get_object_or_404(Book, slug=slug)
    if request.method == 'POST':
        title = book.title
        book.delete()
        messages.success(request, f'Book "{title}" deleted.')
        return redirect('catalog:browse')
    return render(request, 'catalog/book_confirm_delete.html', {'book': book})


@staff_required
def author_create_view(request):
    if request.method == 'POST':
        form = AuthorForm(request.POST, request.FILES)
        if form.is_valid():
            author = form.save()
            messages.success(request, f'Author "{author.name}" created!')
            return redirect('catalog:author_detail', slug=author.slug)
    else:
        form = AuthorForm()
    return render(request, 'catalog/author_form.html', {'form': form, 'action': 'Create'})


@staff_required
def genre_create_view(request):
    if request.method == 'POST':
        form = GenreForm(request.POST)
        if form.is_valid():
            genre = form.save()
            messages.success(request, f'Genre "{genre.name}" created!')
            return redirect('catalog:genre_list')
    else:
        form = GenreForm()
    return render(request, 'catalog/genre_form.html', {'form': form, 'action': 'Create'})


# ─── API-like views for AJAX ────────────────────────────────────

def book_search_api(request):
    """Quick search endpoint for autocomplete."""
    q = request.GET.get('q', '')
    if len(q) < 2:
        return JsonResponse({'results': []})
    books = Book.objects.filter(
        Q(title__icontains=q) | Q(isbn__icontains=q),
        is_active=True
    )[:10]
    results = [{'id': b.id, 'title': b.title, 'authors': b.authors_display, 'slug': b.slug} for b in books]
    return JsonResponse({'results': results})
