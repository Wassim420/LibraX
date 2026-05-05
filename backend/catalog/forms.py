from django import forms
from .models import Book, DigitalBook, Author, Publisher, Genre, BookSeries


class BookForm(forms.ModelForm):
    """Form for creating/editing books."""
    class Meta:
        model = Book
        fields = (
            'title', 'authors', 'publisher', 'genres', 'isbn', 'language',
            'description', 'cover_image', 'publication_date', 'page_count',
            'format_type', 'series', 'series_order', 'is_featured',
        )
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input'}),
            'authors': forms.SelectMultiple(attrs={'class': 'form-input'}),
            'publisher': forms.Select(attrs={'class': 'form-input'}),
            'genres': forms.SelectMultiple(attrs={'class': 'form-input'}),
            'isbn': forms.TextInput(attrs={'class': 'form-input', 'placeholder': '978-X-XXXX-XXXX-X'}),
            'language': forms.Select(attrs={'class': 'form-input'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'rows': 5}),
            'publication_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'page_count': forms.NumberInput(attrs={'class': 'form-input'}),
            'format_type': forms.Select(attrs={'class': 'form-input'}),
            'series': forms.Select(attrs={'class': 'form-input'}),
            'series_order': forms.NumberInput(attrs={'class': 'form-input'}),
        }


class DigitalBookForm(forms.ModelForm):
    """Form for uploading/editing digital book files."""
    class Meta:
        model = DigitalBook
        fields = ('file', 'file_format', 'supports_online_reading')
        widgets = {
            'file_format': forms.Select(attrs={'class': 'form-input'}),
        }


class AuthorForm(forms.ModelForm):
    class Meta:
        model = Author
        fields = ('name', 'biography', 'photo', 'birth_date', 'death_date', 'website', 'nationality')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input'}),
            'biography': forms.Textarea(attrs={'class': 'form-input', 'rows': 4}),
            'birth_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'death_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'website': forms.URLInput(attrs={'class': 'form-input'}),
            'nationality': forms.TextInput(attrs={'class': 'form-input'}),
        }


class GenreForm(forms.ModelForm):
    class Meta:
        model = Genre
        fields = ('name', 'description', 'icon', 'color', 'parent')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
            'icon': forms.TextInput(attrs={'class': 'form-input'}),
            'color': forms.TextInput(attrs={'class': 'form-input', 'type': 'color'}),
            'parent': forms.Select(attrs={'class': 'form-input'}),
        }


class BookSearchForm(forms.Form):
    """Advanced search form."""
    q = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'class': 'form-input search-input', 'placeholder': 'Search by title, author, ISBN...'
    }))
    genre = forms.ModelChoiceField(
        queryset=Genre.objects.all(), required=False, empty_label='All Genres',
        widget=forms.Select(attrs={'class': 'form-input'})
    )
    language = forms.ChoiceField(required=False, choices=[('', 'All Languages')] + list(Book.Language.choices),
        widget=forms.Select(attrs={'class': 'form-input'}))
    format_type = forms.ChoiceField(required=False, choices=[('', 'All Formats')] + list(Book.FormatType.choices),
        widget=forms.Select(attrs={'class': 'form-input'}))
    availability = forms.ChoiceField(required=False, choices=[
        ('', 'Any'),
        ('available', 'Available Now'),
        ('digital', 'Digital Only'),
    ], widget=forms.Select(attrs={'class': 'form-input'}))
    sort = forms.ChoiceField(required=False, choices=[
        ('-created_at', 'Newest First'),
        ('title', 'Title A-Z'),
        ('-average_rating', 'Highest Rated'),
        ('-total_ratings', 'Most Reviewed'),
    ], widget=forms.Select(attrs={'class': 'form-input'}))
