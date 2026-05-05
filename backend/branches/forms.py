from django import forms
from .models import Branch, InterBranchTransfer


class BranchForm(forms.ModelForm):
    class Meta:
        model = Branch
        fields = ('name', 'code', 'address', 'city', 'phone', 'email', 'description', 'image', 'admin', 'is_active')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input'}),
            'code': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'BR-01'}),
            'address': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
            'city': forms.TextInput(attrs={'class': 'form-input'}),
            'phone': forms.TextInput(attrs={'class': 'form-input'}),
            'email': forms.EmailInput(attrs={'class': 'form-input'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'rows': 4}),
            'admin': forms.Select(attrs={'class': 'form-input'}),
        }


class TransferForm(forms.ModelForm):
    class Meta:
        model = InterBranchTransfer
        fields = ('from_branch', 'to_branch', 'book_copy', 'notes')
        widgets = {
            'from_branch': forms.Select(attrs={'class': 'form-input'}),
            'to_branch': forms.Select(attrs={'class': 'form-input'}),
            'book_copy': forms.Select(attrs={'class': 'form-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }
