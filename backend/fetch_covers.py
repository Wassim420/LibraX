import os
import django
import urllib.request
import json
from django.core.files.base import ContentFile

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from catalog.models import Book

def fetch_covers():
    books = Book.objects.all()
    excluded_titles = ["It Ends with Us", "Lessons in Chemistry", "The Midnight Library"]
    
    print("Starting cover fetch process...")
    for book in books:
        if book.title in excluded_titles:
            print(f"Skipping (excluded): {book.title}")
            continue
            
        if book.cover_image:
            print(f"Skipping (already has cover): {book.title}")
            continue

        print(f"Fetching cover for: {book.title}...")
        
        # Search OpenLibrary by title
        search_url = f"https://openlibrary.org/search.json?title={urllib.parse.quote(book.title)}&limit=1"
        try:
            req = urllib.request.Request(search_url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as response:
                data = json.loads(response.read().decode())
                
            if data.get('docs') and data['docs'][0].get('cover_i'):
                cover_id = data['docs'][0]['cover_i']
                image_url = f"https://covers.openlibrary.org/b/id/{cover_id}-L.jpg"
                
                img_req = urllib.request.Request(image_url, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(img_req) as img_res:
                    img_data = img_res.read()
                    
                file_name = f"{book.slug}.jpg"
                book.cover_image.save(file_name, ContentFile(img_data), save=True)
                print(f"  -> Success! Saved as {file_name}")
            else:
                print("  -> No cover found on OpenLibrary.")
        except Exception as e:
            print(f"  -> Error fetching cover: {e}")

if __name__ == '__main__':
    fetch_covers()
