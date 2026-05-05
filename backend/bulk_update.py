import os
import django
import random
import shutil

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from catalog.models import Book, DigitalBook
from django.core.files import File

LOREM_IPSUM = """Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. 
Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat. 
Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. 
Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum.
""" * 100

def run_update():
    print("Starting bulk updates...")

    # 1. Update language to English
    books = Book.objects.all()
    count = books.update(language='en')
    print(f"Updated {count} books to English language.")

    # 2. Check covers
    missing_covers = books.filter(cover_image='')
    if missing_covers.exists():
        print(f"WARNING: {missing_covers.count()} books are missing covers!")
        for b in missing_covers:
            print(f" - {b.title}")
    else:
        print("SUCCESS: All books have a cover image!")

    # 3. Add ebooks for 1/3 of books
    ebooks_dir = os.path.join(os.path.dirname(__file__), 'ebooks')
    if not os.path.exists(ebooks_dir):
        os.makedirs(ebooks_dir)

    target_count = len(books) // 3
    print(f"Selecting {target_count} books to receive ebooks...")
    
    # Shuffle for random selection
    book_list = list(books)
    random.shuffle(book_list)
    selected_books = book_list[:target_count]

    for book in selected_books:
        # Create dummy file in backup dir
        filename = f"{book.slug}.txt"
        backup_path = os.path.join(ebooks_dir, filename)
        
        with open(backup_path, 'w', encoding='utf-8') as f:
            f.write(LOREM_IPSUM)
        
        # Create DigitalBook
        digital_book, created = DigitalBook.objects.get_or_create(
            book=book,
            file_format='txt',
            defaults={'file_size': os.path.getsize(backup_path)}
        )
        
        # Assign file
        with open(backup_path, 'rb') as f:
            digital_book.file.save(filename, File(f), save=True)
            
        # Update format_type on Book
        book.format_type = 'both'
        book.save()
        
    print(f"Created {target_count} ebooks and saved backups to /ebooks folder.")
    print("Bulk update complete!")

if __name__ == '__main__':
    run_update()
