from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta
# Import your models (adjust names based on your actual schema)
# from .models import Loan, Member, Book

@login_required
def manage_loans_view(request):
    # 1. Fetch data for the 'Issue New Loan' Form dropdowns
    # active_members = Member.objects.filter(is_active=True).order_by('last_name')
    # available_books = Book.objects.filter(status='AVAILABLE').order_by('title')
    
    # 2. Fetch data for the active loans table
    # active_loans = Loan.objects.filter(status='ACTIVE').select_related('member', 'book').order_by('due_date')
    
    # Default due date (e.g., 14 days from today)
    default_due_date = timezone.now().date() + timedelta(days=14)

    # --- MOCK DATA FOR TEMPLATE PREVIEW ---
    context = {
        'default_due_date': default_due_date,
        'active_members': [
            {'id': 1, 'get_full_name': 'Ahmed Rami', 'library_id': 'ML-001'},
            {'id': 2, 'get_full_name': 'Sara Benali', 'library_id': 'ML-002'},
        ],
        'available_books': [
            {'id': 101, 'title': 'Clean Code', 'author': 'Robert C. Martin'},
            {'id': 102, 'title': 'Design Patterns', 'author': 'Erich Gamma'},
        ],
        'active_loans': [
            {
                'id': 1042,
                'member': {'first_name': 'Ahmed', 'get_full_name': 'Ahmed Rami', 'library_id': 'ML-001'},
                'book': {'title': 'Le Petit Prince', 'author': 'A. de Saint-Exupéry'},
                'issue_date': timezone.now().date() - timedelta(days=20),
                'due_date': timezone.now().date() - timedelta(days=6),
                'is_overdue': True,
            },
            {
                'id': 1043,
                'member': {'first_name': 'Karim', 'get_full_name': 'Karim Idrissi', 'library_id': 'ML-003'},
                'book': {'title': 'Les Misérables', 'author': 'Victor Hugo'},
                'issue_date': timezone.now().date() - timedelta(days=2),
                'due_date': timezone.now().date() + timedelta(days=12),
                'is_overdue': False,
            }
        ]
    }
    
    return render(request, 'loans.html', context)