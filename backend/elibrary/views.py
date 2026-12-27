from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, FileResponse
from django.utils import timezone
from django.db.models import Count, Avg, F
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .models import ReadingSession, Bookmark, DownloadLog, ReadingList
from catalog.models import Book, DigitalBook


@login_required
def elibrary_home_view(request):
    """Digital library homepage with available ebooks."""
    digital_books = Book.objects.filter(
        format_type__in=['digital', 'both'], is_active=True
    ).prefetch_related('authors', 'genres')

    reading_sessions = ReadingSession.objects.filter(
        user=request.user, is_completed=False
    ).select_related('digital_book__book')[:5]

    reading_list = ReadingList.objects.filter(user=request.user).select_related('book')[:5]

    context = {
        'digital_books': digital_books[:12],
        'continue_reading': reading_sessions,
        'reading_list': reading_list,
    }
    return render(request, 'elibrary/home.html', context)


@login_required
def reader_view(request, book_id):
    """Online book reader."""
    digital_book = get_object_or_404(DigitalBook.objects.select_related('book'), book_id=book_id)
    if not digital_book.book.can_user_access(request.user):
        messages.error(request, 'Your membership does not include this book.')
        return redirect('catalog:book_detail', slug=digital_book.book.slug)

    session, created = ReadingSession.objects.get_or_create(
        user=request.user,
        digital_book=digital_book,
    )

    context = {
        'digital_book': digital_book,
        'session': session,
        'bookmarks': session.bookmarks.all(),
    }
    return render(request, 'elibrary/reader.html', context)


@login_required
def update_progress_api(request, session_id):
    """AJAX endpoint to update reading progress."""
    if request.method == 'POST':
        session = get_object_or_404(ReadingSession, pk=session_id, user=request.user)
        import json
        data = json.loads(request.body)
        session.progress_percent = data.get('progress', session.progress_percent)
        session.current_page = data.get('page', session.current_page)
        if session.progress_percent >= 100:
            session.is_completed = True
        session.save()
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'error': 'POST required'}, status=405)


@login_required
def add_bookmark_api(request, session_id):
    """AJAX endpoint to add a bookmark."""
    if request.method == 'POST':
        session = get_object_or_404(ReadingSession, pk=session_id, user=request.user)
        import json
        data = json.loads(request.body)
        bookmark = Bookmark.objects.create(
            session=session,
            page_number=data.get('page', 0),
            title=data.get('title', ''),
            note=data.get('note', ''),
        )
        return JsonResponse({'status': 'ok', 'id': bookmark.pk})
    return JsonResponse({'error': 'POST required'}, status=405)


@login_required
def download_book_view(request, book_id):
    """Download a digital book file."""
    digital_book = get_object_or_404(DigitalBook, book_id=book_id)

    if not digital_book.book.can_user_access(request.user):
        messages.error(request, 'Your membership does not include this book.')
        return redirect('catalog:book_detail', slug=digital_book.book.slug)

    # Check download quota (0 means the plan includes no downloads)
    if not (request.user.is_staff_user or request.user.is_superuser):
        membership = request.user.active_membership
        limit = membership.plan.max_downloads_per_month if membership else 0
        if limit == 0:
            messages.error(request, 'Downloads are not included in your membership.')
            return redirect('memberships:plans')
        month_start = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        downloads_this_month = DownloadLog.objects.filter(
            user=request.user, downloaded_at__gte=month_start
        ).count()
        if downloads_this_month >= limit:
            messages.error(request, 'You have reached your monthly download limit.')
            return redirect('elibrary:home')

    DownloadLog.objects.create(
        user=request.user,
        digital_book=digital_book,
        ip_address=request.META.get('REMOTE_ADDR'),
    )
    DigitalBook.objects.filter(pk=digital_book.pk).update(total_downloads=F('total_downloads') + 1)

    return FileResponse(
        digital_book.file.open('rb'),
        as_attachment=True,
        filename=f"{digital_book.book.title}.{digital_book.file_format}"
    )


@login_required
def reading_history_view(request):
    """User's reading history."""
    sessions = ReadingSession.objects.filter(
        user=request.user
    ).select_related('digital_book__book').order_by('-last_read_at')

    downloads = DownloadLog.objects.filter(
        user=request.user
    ).select_related('digital_book__book').order_by('-downloaded_at')[:20]

    context = {
        'sessions': sessions,
        'downloads': downloads,
        'completed_count': sessions.filter(is_completed=True).count(),
    }
    return render(request, 'elibrary/history.html', context)


@require_POST
@login_required
def toggle_reading_list(request, book_id):
    """Add/remove book from reading list."""
    book = get_object_or_404(Book, pk=book_id)
    item, created = ReadingList.objects.get_or_create(user=request.user, book=book)
    if not created:
        item.delete()
        messages.info(request, f'"{book.title}" removed from your reading list.')
    else:
        messages.success(request, f'"{book.title}" added to your reading list!')
    referer = request.META.get('HTTP_REFERER')
    if url_has_allowed_host_and_scheme(referer, allowed_hosts={request.get_host()}):
        return redirect(referer)
    return redirect('catalog:browse')
