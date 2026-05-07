from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .api_clients import UnifiedSearch
from .models import DigitalBook, DigitalBookmark
import requests
import json

def browse_view(request):
    """Frontend template for browsing digital library."""
    return render(request, 'digital/browse.html')

def default_shelf_api(request):
    """API endpoint for default shelf."""
    searcher = UnifiedSearch()
    books = searcher.default_shelf()
    return JsonResponse({'books': books})

def search_api(request):
    """API endpoint for searching books."""
    q = request.GET.get('q', '')
    title = request.GET.get('title', '')
    author = request.GET.get('author', '')
    genre = request.GET.get('genre', '')
    isbn = request.GET.get('isbn', '')
    try:
        page = int(request.GET.get('page', 1))
    except ValueError:
        page = 1
        
    offset = (page - 1) * 25
    
    searcher = UnifiedSearch()
    
    # If ISBN search, we just do a generic query for now
    if isbn:
        q = f"isbn:{isbn}"
        
    books = searcher.search(q=q, title=title, author=author, subject=genre, offset=offset)
    return JsonResponse({'books': books})

def book_detail_view(request, source, book_id):
    """Frontend template for viewing a specific book's details."""
    searcher = UnifiedSearch()
    client = searcher.clients.get(source)
    book = None
    
    if client:
        if source == 'openlibrary':
            # OL API for specific book is usually /works/OL...json
            res = client.fetch(f"{client.BASE_URL}/works/{book_id}.json")
            if res:
                # We do a basic mapping
                book = {
                    "id": book_id,
                    "source": "openlibrary",
                    "title": res.get('title', ''),
                    "description": res.get('description', {}).get('value', res.get('description', '')) if isinstance(res.get('description'), dict) else res.get('description', ''),
                    "subjects": res.get('subjects', []),
                    "cover": f"https://covers.openlibrary.org/b/id/{res.get('covers', [''])[0]}-L.jpg" if res.get('covers') else "",
                    "authors": [], # Too complex to fetch author names without extra call
                    "has_full_text": False,
                    "read_url": ""
                }
        elif source == 'google':
            res = client.fetch(f"{client.BASE_URL}/{book_id}", params={'key': getattr(settings, 'GOOGLE_BOOKS_API_KEY', '')})
            if res:
                vol = res.get('volumeInfo', {})
                book = {
                    "id": book_id,
                    "source": "google",
                    "title": vol.get('title', ''),
                    "description": vol.get('description', ''),
                    "authors": vol.get('authors', []),
                    "subjects": vol.get('categories', []),
                    "cover": vol.get('imageLinks', {}).get('thumbnail', '').replace('http:', 'https:'),
                    "has_full_text": res.get('accessInfo', {}).get('viewability') != "NO_PAGES",
                    "preview_url": vol.get('previewLink', '')
                }
        elif source == 'gutenberg':
            res = client.fetch(f"{client.BASE_URL}/books", params={'ids': book_id})
            if res and res.get('results'):
                item = res['results'][0]
                book = {
                    "id": str(item.get('id', '')),
                    "source": "gutenberg",
                    "title": item.get('title', ''),
                    "authors": [a.get('name', '') for a in item.get('authors', [])],
                    "cover": item.get('formats', {}).get('image/jpeg', ''),
                    "subjects": item.get('subjects', []) + item.get('bookshelves', []),
                    "has_full_text": True,
                    "read_url": f"/digital/books/gutenberg/{item['id']}/read/"
                }

    context = {
        'source': source,
        'book_id': book_id,
        'book': book,
    }
    return render(request, 'digital/detail.html', context)

def read_gutenberg_view(request, book_id):
    """Fetch full text from Gutenberg and render reader."""
    text_url = f"https://gutendex.com/books/{book_id}" 
    # Wait, the user specified RapidAPI /text endpoint or Gutenberg text
    # Actually, Gutenberg texts are available at https://www.gutenberg.org/files/{id}/{id}-0.txt
    
    try:
        # Fallback to direct gutenberg txt
        response = requests.get(f"https://www.gutenberg.org/cache/epub/{book_id}/pg{book_id}.txt", timeout=5)
        response.raise_for_status()
        text_content = response.text
    except Exception:
        text_content = "Failed to load book text."
        
    context = {
        'text_content': text_content,
        'book_id': book_id,
    }
    return render(request, 'digital/reader.html', context)

@login_required
def toggle_bookmark_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            # Create or get DigitalBook in local cache
            book, created = DigitalBook.objects.get_or_create(
                external_id=data.get('id'),
                source_api=data.get('source'),
                defaults={
                    'title': data.get('title', ''),
                    'isbn': data.get('isbn', ''),
                    'cover_url': data.get('cover', ''),
                    'language': data.get('language', 'en'),
                    'has_full_text': data.get('has_full_text', False),
                    'read_url': data.get('read_url', ''),
                    'authors': data.get('authors', []),
                    'subjects': data.get('subjects', [])
                }
            )
            
            # Toggle bookmark
            bookmark, created = DigitalBookmark.objects.get_or_create(
                user=request.user,
                book=book
            )
            if not created:
                bookmark.delete()
                return JsonResponse({'status': 'removed'})
            return JsonResponse({'status': 'added'})
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    return JsonResponse({'error': 'Invalid method'}, status=405)

@login_required
def my_shelf_view(request):
    bookmarks = DigitalBookmark.objects.filter(user=request.user).select_related('book')
    return render(request, 'digital/shelf.html', {'bookmarks': bookmarks})
