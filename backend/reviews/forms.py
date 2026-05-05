from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ('rating', 'title', 'content')
        widgets = {
            'rating': forms.NumberInput(attrs={'class': 'form-input', 'min': 1, 'max': 5}),
            'title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Review title...'}),
            'content': forms.Textarea(attrs={'class': 'form-input', 'rows': 5, 'placeholder': 'Write your review...'}),
        }
