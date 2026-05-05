from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta

from .models import Reservation
from catalog.models import Book
from accounts.decorators import staff_required


@login_required
def reserve_book_view(request, book_id):
    """Member reserves a book."""
    book = get_object_or_404(Book, pk=book_id)

    existing = Reservation.objects.filter(
        user=request.user, book=book, status__in=['waiting', 'notified']
    ).first()
    if existing:
        messages.info(request, 'You already have a reservation for this book.')
        return redirect('catalog:book_detail', slug=book.slug)

    if request.method == 'POST':
        branch_id = request.POST.get('branch')
        position = Reservation.objects.filter(
            book=book, status='waiting'
        ).count() + 1

        Reservation.objects.create(
            user=request.user,
            book=book,
            branch_id=branch_id if branch_id else None,
            position_in_queue=position,
        )
        messages.success(request, f'Reservation placed! You are #{position} in queue.')
        return redirect('reservations:my_reservations')

    from branches.models import Branch
    branches = Branch.objects.filter(is_active=True)
    return render(request, 'reservations/reserve_form.html', {'book': book, 'branches': branches})


@login_required
def my_reservations_view(request):
    """Member's active reservations."""
    reservations = Reservation.objects.filter(
        user=request.user
    ).select_related('book', 'branch').order_by('-reserved_at')
    context = {
        'active': reservations.filter(status__in=['waiting', 'notified']),
        'history': reservations.filter(status__in=['fulfilled', 'expired', 'cancelled']),
    }
    return render(request, 'reservations/my_reservations.html', context)


@login_required
def cancel_reservation_view(request, pk):
    reservation = get_object_or_404(
        Reservation, pk=pk, user=request.user, status__in=['waiting', 'notified']
    )
    if request.method == 'POST':
        reservation.status = Reservation.Status.CANCELLED
        reservation.save()
        messages.info(request, 'Reservation cancelled.')
        return redirect('reservations:my_reservations')
    return render(request, 'reservations/cancel_confirm.html', {'reservation': reservation})


@staff_required
def reservation_admin_view(request):
    reservations = Reservation.objects.select_related(
        'user', 'book', 'branch'
    ).order_by('status', 'position_in_queue')
    context = {
        'reservations': reservations,
        'waiting_count': reservations.filter(status='waiting').count(),
    }
    return render(request, 'reservations/admin_list.html', context)


@staff_required
def fulfill_reservation_view(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk)
    reservation.status = Reservation.Status.FULFILLED
    reservation.fulfilled_at = timezone.now()
    reservation.save()
    messages.success(request, f'Reservation fulfilled for {reservation.user.get_full_name()}.')
    return redirect('reservations:admin_list')
