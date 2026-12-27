from django.db import models
from django.utils.text import slugify
from django.urls import reverse


class Author(models.Model):
    """Book author with biography and portfolio."""
    name = models.CharField(max_length=250, verbose_name='Full Name')
    slug = models.SlugField(max_length=250, unique=True, blank=True)
    biography = models.TextField(blank=True, verbose_name='Biography')
    photo = models.ImageField(upload_to='authors/', blank=True, null=True)
    birth_date = models.DateField(null=True, blank=True)
    death_date = models.DateField(null=True, blank=True)
    website = models.URLField(blank=True)
    nationality = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Author'
        verbose_name_plural = 'Authors'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('catalog:author_detail', kwargs={'slug': self.slug})

    @property
    def book_count(self):
        return self.books.count()


class Publisher(models.Model):
    """Book publisher."""
    name = models.CharField(max_length=250, unique=True)
    slug = models.SlugField(max_length=250, unique=True, blank=True)
    address = models.TextField(blank=True)
    website = models.URLField(blank=True)
    email = models.EmailField(blank=True)
    logo = models.ImageField(upload_to='publishers/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Genre(models.Model):
    """Book genre/category."""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text='Icon class name')
    color = models.CharField(max_length=7, default='#6366f1', help_text='Hex color code')
    parent = models.ForeignKey(
        'self', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='children', verbose_name='Parent Genre'
    )

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def book_count(self):
        return self.books.count()


class BookSeries(models.Model):
    """A series of related books (e.g., Harry Potter series)."""
    name = models.CharField(max_length=250)
    slug = models.SlugField(max_length=250, unique=True, blank=True)
    description = models.TextField(blank=True)
    cover_image = models.ImageField(upload_to='series/', blank=True, null=True)

    class Meta:
        verbose_name = 'Book Series'
        verbose_name_plural = 'Book Series'
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def book_count(self):
        return self.books.count()


class Book(models.Model):
    """Core book model — unified catalog for physical and digital books."""

    class FormatType(models.TextChoices):
        PHYSICAL = 'physical', 'Physical'
        DIGITAL = 'digital', 'Digital'
        BOTH = 'both', 'Both'

    class Language(models.TextChoices):
        FRENCH = 'fr', 'French'
        ENGLISH = 'en', 'English'
        ARABIC = 'ar', 'Arabic'
        SPANISH = 'es', 'Spanish'
        GERMAN = 'de', 'German'
        OTHER = 'other', 'Other'

    title = models.CharField(max_length=500, verbose_name='Title')
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    authors = models.ManyToManyField(Author, related_name='books', verbose_name='Authors')
    publisher = models.ForeignKey(
        Publisher, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='books'
    )
    genres = models.ManyToManyField(Genre, related_name='books', verbose_name='Genres')
    isbn = models.CharField(max_length=20, unique=True, blank=True, null=True, verbose_name='ISBN')
    language = models.CharField(
        max_length=10, choices=Language.choices, default=Language.FRENCH
    )
    minimum_tier = models.CharField(
        max_length=20, default='free',
        help_text='Minimum membership tier required to access this book.'
    )
    description = models.TextField(blank=True, verbose_name='Description')
    cover_image = models.ImageField(
        upload_to='books/covers/', blank=True, null=True,
        verbose_name='Cover Image'
    )
    publication_date = models.DateField(null=True, blank=True)
    page_count = models.PositiveIntegerField(null=True, blank=True)
    format_type = models.CharField(
        max_length=10, choices=FormatType.choices, default=FormatType.PHYSICAL
    )
    series = models.ForeignKey(
        BookSeries, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='books'
    )
    series_order = models.PositiveIntegerField(null=True, blank=True)
    average_rating = models.DecimalField(
        max_digits=3, decimal_places=2, default=0
    )
    total_ratings = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Book'
        verbose_name_plural = 'Books'

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
            # Ensure uniqueness
            if Book.objects.filter(slug=self.slug).exists():
                self.slug = f"{self.slug}-{self.isbn or 'x'}"
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('catalog:book_detail', kwargs={'slug': self.slug})

    def can_user_access(self, user):
        """Check if user meets the minimum tier requirement."""
        if self.minimum_tier == 'free':
            return True
        if not user.is_authenticated:
            return False
        if getattr(user, 'role', '') in ['super_admin', 'library_admin', 'librarian']:
            return True
            
        membership = getattr(user, 'active_membership', None)
        if not membership:
            return False
            
        tier_levels = {
            'free': 0,
            'silver': 1,
            'gold': 2,
            'platinum': 3,
            'premium': 4,
            'black': 5,
        }
        user_tier = membership.plan.tier
        return tier_levels.get(user_tier, 0) >= tier_levels.get(self.minimum_tier, 0)

    @property
    def authors_display(self):
        return ', '.join(a.name for a in self.authors.all())

    @property
    def genres_display(self):
        return ', '.join(g.name for g in self.genres.all())

    @property
    def has_digital(self):
        return self.format_type in ['digital', 'both']

    @property
    def has_physical(self):
        return self.format_type in ['physical', 'both']

    @property
    def total_copies(self):
        return self.copies.count()

    @property
    def available_copies(self):
        return self.copies.filter(status='available').count()

    def update_rating(self):
        from django.db.models import Avg, Count
        stats = self.reviews.filter(is_approved=True).aggregate(
            avg=Avg('rating'), total=Count('id')
        )
        self.average_rating = round(stats['avg'] or 0, 2)
        self.total_ratings = stats['total']
        # update() rather than save(): the book may be mid-deletion
        Book.objects.filter(pk=self.pk).update(
            average_rating=self.average_rating, total_ratings=self.total_ratings
        )


class DigitalBook(models.Model):
    """Digital version of a book (PDF, ePub, MOBI)."""

    class FileFormat(models.TextChoices):
        PDF = 'pdf', 'PDF'
        EPUB = 'epub', 'ePub'
        MOBI = 'mobi', 'MOBI'

    book = models.OneToOneField(
        Book, on_delete=models.CASCADE, related_name='digital_version'
    )
    file = models.FileField(upload_to='ebooks/')
    file_format = models.CharField(max_length=10, choices=FileFormat.choices)
    file_size = models.PositiveIntegerField(
        help_text='File size in bytes'
    )
    supports_online_reading = models.BooleanField(default=True)
    total_downloads = models.PositiveIntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Digital Book'
        verbose_name_plural = 'Digital Books'

    def __str__(self):
        return f"{self.book.title} ({self.get_file_format_display()})"

    @property
    def file_size_display(self):
        """Human-readable file size."""
        size = self.file_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"
