from django import forms
from .models import BookCopy


class BookCopyForm(forms.ModelForm):
    class Meta:
        model = BookCopy
        fields = ('book', 'branch', 'shelf_location', 'condition', 'status', 'acquisition_price', 'notes')
        widgets = {
            'book': forms.Select(attrs={'class': 'form-input'}),
            'branch': forms.Select(attrs={'class': 'form-input'}),
            'shelf_location': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'A3-S2'}),
            'condition': forms.Select(attrs={'class': 'form-input'}),
            'status': forms.Select(attrs={'class': 'form-input'}),
            'acquisition_price': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }
