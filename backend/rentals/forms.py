from django import forms
from .models import Rental, RentalReturn


class RentalCreateForm(forms.ModelForm):
    class Meta:
        model = Rental
        fields = ('member', 'book_copy', 'due_date', 'notes')
        widgets = {
            'member': forms.Select(attrs={'class': 'form-input'}),
            'book_copy': forms.Select(attrs={'class': 'form-input'}),
            'due_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from inventory.models import BookCopy
        from accounts.models import CustomUser
        self.fields['book_copy'].queryset = BookCopy.objects.filter(status='available').select_related('book', 'branch')
        self.fields['member'].queryset = CustomUser.objects.filter(role='member', is_active=True)
        self.fields['due_date'].required = False


class RentalReturnForm(forms.ModelForm):
    class Meta:
        model = RentalReturn
        fields = ('return_condition', 'damage_description', 'damage_fee')
        widgets = {
            'return_condition': forms.Select(attrs={'class': 'form-input'}),
            'damage_description': forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'Describe any damage...'}),
            'damage_fee': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'}),
        }
