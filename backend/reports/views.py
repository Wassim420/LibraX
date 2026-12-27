from django.shortcuts import render
from django.db.models import Count, Sum, Q, Avg, F
from django.utils import timezone
from datetime import datetime, timedelta
from django.http import JsonResponse

from accounts.decorators import admin_required, staff_required
from accounts.params import int_param
from accounts.models import CustomUser
from catalog.models import Book, Genre
from inventory.models import BookCopy
from rentals.models import Rental
from payments.models import Payment
from memberships.models import Membership
from branches.models import Branch
from reviews.models import Review


@admin_required
def dashboard_view(request):
    """Main admin dashboard with real-time stats."""
    now = timezone.now()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    # Core stats
    total_books = Book.objects.filter(is_active=True).count()
    total_copies = BookCopy.objects.count()
    total_members = CustomUser.objects.filter(role='member').count()
    active_rentals = Rental.objects.filter(status='active').count()
    overdue_rentals = Rental.objects.filter(status='overdue').count()
    pending_rentals = Rental.objects.filter(status='pending').count()

    # This month
    new_members_month = CustomUser.objects.filter(
        date_joined__gte=month_start, role='member'
    ).count()
    rentals_month = Rental.objects.filter(rental_date__gte=month_start).count()
    revenue_month = Payment.objects.filter(
        status='completed', completed_at__gte=month_start
    ).aggregate(total=Sum('amount'))['total'] or 0

    # Overdue books
    overdue_list = Rental.objects.filter(
        status__in=['active', 'overdue'],
        due_date__lt=now.date()
    ).select_related('member', 'book_copy__book')[:10]

    # Recent rentals
    recent_rentals = Rental.objects.select_related(
        'member', 'book_copy__book'
    ).order_by('-rental_date')[:5]

    # Most popular books
    popular_books = Book.objects.annotate(
        rental_count=Count('copies__rentals')
    ).order_by('-rental_count')[:5]

    context = {
        'total_books': total_books,
        'total_copies': total_copies,
        'total_members': total_members,
        'active_rentals': active_rentals,
        'overdue_rentals': overdue_rentals,
        'pending_rentals': pending_rentals,
        'new_members_month': new_members_month,
        'rentals_month': rentals_month,
        'revenue_month': revenue_month,
        'overdue_list': overdue_list,
        'recent_rentals': recent_rentals,
        'popular_books': popular_books,
    }
    return render(request, 'reports/dashboard.html', context)


@admin_required
def rental_report_view(request):
    """Rental analytics report."""
    days = int_param(request.GET.get('period'), default=30, minimum=1, maximum=3650)
    period = str(days)
    start_date = timezone.now() - timedelta(days=days)

    rentals = Rental.objects.filter(rental_date__gte=start_date)

    most_borrowed = Book.objects.annotate(
        rental_count=Count('copies__rentals', filter=Q(copies__rentals__rental_date__gte=start_date))
    ).order_by('-rental_count')[:10]

    stats = {
        'total': rentals.count(),
        'active': rentals.filter(status='active').count(),
        'returned': rentals.filter(status='returned').count(),
        'overdue': rentals.filter(status='overdue').count(),
        'avg_duration': rentals.filter(
            return_date__isnull=False
        ).count(),  # placeholder for actual avg calc
    }

    context = {
        'stats': stats,
        'most_borrowed': most_borrowed,
        'period': period,
    }
    return render(request, 'reports/rental_report.html', context)


@admin_required
def revenue_report_view(request):
    """Revenue analytics."""
    payments = Payment.objects.filter(status='completed')

    by_type = payments.values('payment_type').annotate(
        total=Sum('amount'), count=Count('id')
    ).order_by('-total')

    monthly = []
    today = timezone.localdate()
    for i in range(12):
        # Count in whole months so every window starts on the 1st
        index = today.year * 12 + today.month - 1 - i
        month_start = timezone.make_aware(datetime(index // 12, index % 12 + 1, 1))
        month_end = timezone.make_aware(datetime((index + 1) // 12, (index + 1) % 12 + 1, 1))
        total = payments.filter(
            completed_at__gte=month_start, completed_at__lt=month_end
        ).aggregate(total=Sum('amount'))['total'] or 0
        monthly.append({'month': month_start.strftime('%b %Y'), 'total': float(total)})

    context = {
        'by_type': by_type,
        'monthly': list(reversed(monthly)),
        'total_revenue': payments.aggregate(total=Sum('amount'))['total'] or 0,
    }
    return render(request, 'reports/revenue_report.html', context)


@admin_required
def member_report_view(request):
    """Member analytics."""
    members = CustomUser.objects.filter(role='member')

    top_readers = members.annotate(
        rental_count=Count('rentals')
    ).order_by('-rental_count')[:10]

    membership_distribution = Membership.objects.filter(
        is_active=True
    ).values('plan__name').annotate(count=Count('id'))

    context = {
        'total_members': members.count(),
        'active_members': members.filter(is_active=True).count(),
        'top_readers': top_readers,
        'membership_distribution': membership_distribution,
    }
    return render(request, 'reports/member_report.html', context)


@admin_required
def branch_report_view(request):
    """Branch comparison report."""
    branches = Branch.objects.filter(is_active=True).annotate(
        # distinct: joining rentals repeats each copy once per rental
        total_copies=Count('book_copies', distinct=True),
        available_count=Count('book_copies', filter=Q(book_copies__status='available'), distinct=True),
        rented_count=Count('book_copies', filter=Q(book_copies__status='rented'), distinct=True),
        rental_count=Count('book_copies__rentals', distinct=True),
    )
    context = {'branches': branches}
    return render(request, 'reports/branch_report.html', context)


@admin_required
def chart_data_api(request):
    """API endpoint for chart data."""
    chart_type = request.GET.get('type', 'rentals')
    days = int_param(request.GET.get('days'), default=30, minimum=1, maximum=366)

    if chart_type == 'rentals':
        data = []
        for i in range(days):
            date = (timezone.now() - timedelta(days=days - 1 - i)).date()
            count = Rental.objects.filter(rental_date__date=date).count()
            data.append({'date': date.strftime('%b %d'), 'count': count})
        return JsonResponse({'data': data})

    elif chart_type == 'genres':
        genres = Genre.objects.annotate(
            count=Count('books')
        ).order_by('-count')[:8]
        data = [{'name': g.name, 'count': g.count, 'color': g.color} for g in genres]
        return JsonResponse({'data': data})

    return JsonResponse({'data': []})
