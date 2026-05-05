from django.shortcuts import render
from django.views import View
from django.utils import timezone
from datetime import timedelta
from django.shortcuts import render, redirect
from django.contrib.auth import logout

class HomeView(View):
    def get(self, request):
        return render(request, 'base/home.html', {})



def dashboard_view(request):
    context = {
        'total_items': 3245,
        'items_added_this_month': 48,
        'active_users': 412,
        'users_added_this_month': 23,
        'pending_items': [
            {
                'user': {'first_name': 'Ahmed', 'get_full_name': 'Ahmed Rami', 'id': 'ML-001'},
                'title': 'Le Petit Prince',
                'subtitle': 'A. de Saint-Exupéry',
                'days_pending': 12,
            },
            {
                'user': {'first_name': 'Sara', 'get_full_name': 'Sara Benali', 'id': 'ML-002'},
                'title': '1984',
                'subtitle': 'George Orwell',
                'days_pending': 7,
            }
        ]
    }
    
    return render(request, 'dashboard.html', context)


def manage_loans_view(request):
    default_due_date = timezone.now().date() + timedelta(days=14)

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

# Create your views here.
def books_list_view(request):
    
    return render(request, 'books.html', {})

def members_list_view(request):
    
    return render(request, 'members.html', {})

def logout_view(request):
    logout(request) 

    return redirect('/admin/')