import requests
import concurrent.futures
from django.conf import settings
from django.core.cache import cache

class BaseAPIClient:
    timeout = 5

    def fetch(self, url, params=None, headers=None):
        try:
            response = requests.get(url, params=params, headers=headers, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            return None

class OpenLibraryClient(BaseAPIClient):
    BASE_URL = "https://openlibrary.org"

    def search(self, q=None, title=None, author=None, subject=None, offset=0, limit=25):
        params = {'limit': limit, 'offset': offset}
        if q:
            params['q'] = q
        if title:
            params['title'] = title
        if author:
            params['author'] = author
        if subject:
            params['subject'] = subject

        data = self.fetch(f"{self.BASE_URL}/search.json", params=params)
        if not data or 'docs' not in data:
            return []

        books = []
        for doc in data['docs']:
            # Normalization
            isbn = doc.get('isbn', [''])[0] if doc.get('isbn') else ''
            cover_url = f"https://covers.openlibrary.org/b/id/{doc['cover_i']}-L.jpg" if doc.get('cover_i') else ""
            books.append({
                "id": doc.get('key', '').replace('/works/', ''),
                "source": "openlibrary",
                "title": doc.get('title', ''),
                "authors": doc.get('author_name', []),
                "cover": cover_url,
                "subjects": doc.get('subject', [])[:5],
                "page_count": doc.get('number_of_pages_median'),
                "description": "", # OpenLibrary search doesn't return full description usually
                "language": doc.get('language', ['en'])[0] if doc.get('language') else 'en',
                "isbn": isbn,
                "has_full_text": doc.get('has_fulltext', False),
                "read_url": f"https://archive.org/details/{doc['ocaid']}" if doc.get('ocaid') else "",
                "preview_url": None
            })
        return books

    def default_shelf(self):
        # Using a trending query for default
        return self.search(q="trending", limit=10)


class GoogleBooksClient(BaseAPIClient):
    BASE_URL = "https://www.googleapis.com/books/v1/volumes"
    
    def __init__(self):
        self.api_key = getattr(settings, 'GOOGLE_BOOKS_API_KEY', '')

    def search(self, q=None, title=None, author=None, subject=None, offset=0, limit=25):
        query_parts = []
        if q: query_parts.append(q)
        if title: query_parts.append(f"intitle:{title}")
        if author: query_parts.append(f"inauthor:{author}")
        if subject: query_parts.append(f"subject:{subject}")
        
        query_str = " ".join(query_parts) if query_parts else "bestsellers"
        
        params = {
            'q': query_str,
            'startIndex': offset,
            'maxResults': min(limit, 40), # Google allows max 40
        }
        if self.api_key:
            params['key'] = self.api_key

        data = self.fetch(self.BASE_URL, params=params)
        if not data or 'items' not in data:
            return []

        books = []
        for item in data['items']:
            vol = item.get('volumeInfo', {})
            isbns = vol.get('industryIdentifiers', [])
            isbn = next((i['identifier'] for i in isbns if i['type'] == 'ISBN_13'), "")
            if not isbn:
                isbn = next((i['identifier'] for i in isbns if i['type'] == 'ISBN_10'), "")
            
            books.append({
                "id": item.get('id', ''),
                "source": "google",
                "title": vol.get('title', ''),
                "authors": vol.get('authors', []),
                "cover": vol.get('imageLinks', {}).get('thumbnail', '').replace('http:', 'https:'),
                "subjects": vol.get('categories', []),
                "page_count": vol.get('pageCount'),
                "description": vol.get('description', ''),
                "language": vol.get('language', 'en'),
                "isbn": isbn,
                "has_full_text": item.get('accessInfo', {}).get('viewability') != "NO_PAGES",
                "read_url": "",
                "preview_url": vol.get('previewLink', '')
            })
        return books

    def default_shelf(self):
        return self.search(q="bestsellers", limit=10)


class GutenbergClient(BaseAPIClient):
    BASE_URL = "https://gutendex.com"

    def search(self, q=None, title=None, author=None, subject=None, offset=0, limit=25):
        # Gutendex pagination is page-based (32 items per page). 
        # offset 0 = page 1.
        page = (offset // 32) + 1
        params = {'page': page}
        
        search_terms = []
        if q: search_terms.append(q)
        if title: search_terms.append(title)
        if author: search_terms.append(author)
        
        if search_terms:
            params['search'] = " ".join(search_terms)
            
        if subject:
            params['topic'] = subject

        data = self.fetch(f"{self.BASE_URL}/books", params=params)
        if not data or 'results' not in data:
            return []

        books = []
        # Return only up to 'limit' to normalize
        results = data['results'][:limit]
        for item in results:
            books.append({
                "id": str(item.get('id', '')),
                "source": "gutenberg",
                "title": item.get('title', ''),
                "authors": [a.get('name', '') for a in item.get('authors', [])],
                "cover": item.get('formats', {}).get('image/jpeg', ''),
                "subjects": item.get('subjects', []) + item.get('bookshelves', []),
                "page_count": None,
                "description": "",
                "language": item.get('languages', ['en'])[0],
                "isbn": "",
                "has_full_text": True,
                "read_url": f"/digital/books/gutenberg/{item['id']}/read/",
                "preview_url": None
            })
        return books

    def default_shelf(self):
        # Popular books on gutenberg
        return self.search(limit=5)


class UnifiedSearch:
    def __init__(self):
        self.clients = {
            'openlibrary': OpenLibraryClient(),
            'google': GoogleBooksClient(),
            'gutenberg': GutenbergClient()
        }

    def default_shelf(self):
        cache_key = 'digital_default_shelf'
        cached = cache.get(cache_key)
        if cached:
            return cached

        results = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            future_to_client = {
                executor.submit(client.default_shelf): name 
                for name, client in self.clients.items()
            }
            for future in concurrent.futures.as_completed(future_to_client):
                try:
                    data = future.result()
                    results.extend(data)
                except Exception as e:
                    pass

        merged = self._deduplicate(results)
        cache.set(cache_key, merged, getattr(settings, 'DIGITAL_BOOKS_CACHE_TTL', 3600))
        return merged

    def search(self, q=None, title=None, author=None, subject=None, offset=0):
        # Generate cache key
        cache_key = f"digital_search_{q}_{title}_{author}_{subject}_{offset}"
        cached = cache.get(cache_key)
        if cached:
            return cached

        results = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            future_to_client = {
                executor.submit(client.search, q, title, author, subject, offset): name 
                for name, client in self.clients.items()
            }
            for future in concurrent.futures.as_completed(future_to_client):
                try:
                    data = future.result()
                    results.extend(data)
                except Exception as e:
                    pass

        merged = self._deduplicate(results)
        cache.set(cache_key, merged, getattr(settings, 'DIGITAL_BOOKS_CACHE_TTL', 3600))
        return merged

    def get_book(self, source, book_id):
        # Special method for ISBN lookup or direct ID
        pass # Implemented in views via direct client access

    def _deduplicate(self, books):
        """Merge books with the same ISBN or exactly the same title and author."""
        seen_isbn = {}
        seen_title_author = {}
        merged = []

        # Sort books to favor Google Books > OpenLibrary > Gutenberg for rich metadata
        source_priority = {'google': 0, 'openlibrary': 1, 'gutenberg': 2}
        books.sort(key=lambda x: source_priority.get(x['source'], 99))

        for book in books:
            isbn = book.get('isbn')
            title = book.get('title', '').lower().strip()
            author = book['authors'][0].lower().strip() if book.get('authors') else ""
            ta_key = f"{title}_{author}"

            if isbn and isbn in seen_isbn:
                continue
            if ta_key and ta_key in seen_title_author:
                continue

            if isbn:
                seen_isbn[isbn] = True
            seen_title_author[ta_key] = True
            merged.append(book)

        return merged
