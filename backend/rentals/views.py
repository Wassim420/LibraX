from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.utils import timezone
from django.db import transaction
from django.db.models import Q, Count
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from datetime import timedelta

from .models import Rental, RentalReturn, RentalRenewal, RentalConfig
from .forms import RentalCreateForm, RentalReturnForm
from inventory.models import BookCopy
from accounts.decorators import staff_required
from accounts.models import ActivityLog
from payments.services import sync_fine_payment


@staff_required
def rental_list_view(request):
    """List all rentals with filters."""
    rentals = Rental.objects.select_related(
        'member', 'book_copy__book', 'book_copy__branch'
    ).all()

    status = request.GET.get('status', '')
    q = request.GET.get('q', '')

    if status:
        rentals = rentals.filter(status=status)
    if q:
        rentals = rentals.filter(
            Q(member__first_name__icontains=q) |
            Q(member__last_name__icontains=q) |
            Q(member__library_id__icontains=q) |
            Q(book_copy__book__title__icontains=q) |
            Q(book_copy__barcode__icontains=q)
        )

    paginator = Paginator(rentals, 20)
    page = request.GET.get('page', 1)
    rentals_page = paginator.get_page(page)

    context = {
        'rentals': rentals_page,
        'status_choices': Rental.Status.choices,
        'active_count': Rental.objects.filter(status='active').count(),
        'overdue_count': Rental.objects.filter(status='overdue').count(),
        'pending_count': Rental.objects.filter(status='pending').count(),
    }
    return render(request, 'rentals/rental_list.html', context)


@staff_required
def rental_create_view(request):
    """Issue a new rental."""
    if request.method == 'POST':
        form = RentalCreateForm(request.POST)
        if form.is_valid():
            rental = form.save(commit=False)
            rental.issued_by = request.user
            rental.status = Rental.Status.ACTIVE

            # Set due date based on config
            config = RentalConfig.objects.filter(
                branch=rental.book_copy.branch
            ).first() or RentalConfig.objects.filter(branch=None).first()
            duration = config.default_duration_days if config else 14
            
            # Add membership bonus days and check limit
            membership = getattr(rental.member, 'active_membership', None)
            if membership:
                current_rentals = Rental.objects.filter(member=rental.member, status__in=['active', 'pending', 'overdue']).count()
                if current_rentals >= membership.plan.max_physical_rentals:
                    messages.error(request, f'Member has reached their limit of {membership.plan.max_physical_rentals} physical rentals.')
                    return render(request, 'rentals/rental_form.html', {'form': form})
                duration += membership.plan.rental_days_bonus
            else:
                messages.error(request, 'Member does not have an active membership.')
                return render(request, 'rentals/rental_form.html', {'form': form})
                
            if not rental.due_date:
                rental.due_date = timezone.now().date() + timedelta(days=duration)

            rental.save()

            # Update book copy status
            rental.book_copy.status = 'rented'
            rental.book_copy.save()

            ActivityLog.objects.create(
                user=request.user,
                action=ActivityLog.ActionType.RENTAL_CREATE,
                description=f'Issued "{rental.book_copy.book.title}" to {rental.member.get_full_name()}',
            )
            messages.success(request, f'Rental created successfully!')
            return redirect('rentals:list')
    else:
        form = RentalCreateForm()
    return render(request, 'rentals/rental_form.html', {'form': form})


@staff_required
def rental_detail_view(request, pk):
    rental = get_object_or_404(
        Rental.objects.select_related('member', 'book_copy__book', 'book_copy__branch', 'issued_by'),
        pk=pk
    )
    renewals = rental.renewals.all().order_by('-renewed_at')
    return_report = getattr(rental, 'return_report', None)
    context = {
        'rental': rental,
        'renewals': renewals,
        'return_report': return_report,
        'calculated_fine': rental.current_fine,
    }
    return render(request, 'rentals/rental_detail.html', context)


@require_POST
@staff_required
@transaction.atomic
def rental_approve_view(request, pk):
    rental = get_object_or_404(
        Rental.objects.select_for_update(), pk=pk, status=Rental.Status.PENDING
    )
    
    membership = getattr(rental.member, 'active_membership', None)
    if membership:
        current_rentals = Rental.objects.filter(member=rental.member, status__in=['active', 'pending', 'overdue']).count()
        if (current_rentals - 1) >= membership.plan.max_physical_rentals:
            messages.error(request, f'Member has reached their limit of {membership.plan.max_physical_rentals} physical rentals.')
            return redirect('rentals:detail', pk=pk)
    else:
        messages.error(request, 'Member does not have an active membership.')
        return redirect('rentals:detail', pk=pk)

    rental.status = Rental.Status.ACTIVE
    rental.issued_by = request.user
    rental.save()
    rental.book_copy.status = 'rented'
    rental.book_copy.save()
    messages.success(request, 'Rental approved!')
    return redirect('rentals:detail', pk=pk)


@staff_required
@transaction.atomic
def rental_return_view(request, pk):
    """Process a book return."""
    rental = get_object_or_404(Rental.objects.select_for_update(), pk=pk)
    if rental.status in [Rental.Status.RETURNED, Rental.Status.CANCELLED]:
        messages.error(request, 'This rental is already completed.')
        return redirect('rentals:detail', pk=pk)

    if request.method == 'POST':
        form = RentalReturnForm(request.POST)
        if form.is_valid():
            return_report = form.save(commit=False)
            return_report.rental = rental
            return_report.processed_by = request.user
            return_report.save()

            # Update rental
            # The late fine must be worked out before the status changes:
            # a returned rental is no longer overdue.
            late_fine = rental.calculate_fine()
            rental.status = Rental.Status.RETURNED
            rental.return_date = timezone.now()
            rental.fine_amount = late_fine + return_report.damage_fee
            outstanding = sync_fine_payment(rental, rental.fine_amount)
            rental.fine_paid = rental.fine_amount > 0 and outstanding is None
            rental.save()

            # Update book copy
            if return_report.return_condition == 'lost':
                rental.book_copy.status = 'retired'
                rental.book_copy.condition = 'lost'
            elif return_report.return_condition == 'damaged':
                rental.book_copy.status = 'maintenance'
                rental.book_copy.condition = 'damaged'
            else:
                rental.book_copy.status = 'available'
            rental.book_copy.save()

            ActivityLog.objects.create(
                user=request.user,
                action=ActivityLog.ActionType.RENTAL_RETURN,
                description=f'Returned "{rental.book_copy.book.title}" from {rental.member.get_full_name()}',
            )
            messages.success(request, 'Book returned successfully!')
            return redirect('rentals:detail', pk=pk)
    else:
        form = RentalReturnForm()

    context = {
        'rental': rental,
        'form': form,
        'calculated_fine': rental.calculate_fine(),
    }
    return render(request, 'rentals/rental_return.html', context)


@login_required
def rental_renew_view(request, pk):
    """Renew a rental (extend due date)."""
    rental = get_object_or_404(Rental, pk=pk)
    is_staff = request.user.is_staff_user or request.user.is_superuser
    if rental.member != request.user and not is_staff:
        raise PermissionDenied("You can only renew your own rentals.")

    def back():
        # The detail page is staff-only
        if is_staff:
            return redirect('rentals:detail', pk=pk)
        return redirect('rentals:my_rentals')

    if not rental.can_renew():
        messages.error(request, 'This rental cannot be renewed.')
        return back()

    if request.method == 'POST':
        config = RentalConfig.objects.filter(
            branch=rental.book_copy.branch
        ).first() or RentalConfig.objects.filter(branch=None).first()
        duration = config.default_duration_days if config else 14
        
        membership = getattr(rental.member, 'active_membership', None)
        if membership:
            duration += membership.plan.rental_days_bonus

        old_due = rental.due_date
        rental.due_date = timezone.now().date() + timedelta(days=duration)
        rental.renewals_count += 1
        rental.save()

        RentalRenewal.objects.create(
            rental=rental,
            previous_due_date=old_due,
            new_due_date=rental.due_date,
            renewed_by=request.user,
        )

        ActivityLog.objects.create(
            user=request.user,
            action=ActivityLog.ActionType.RENTAL_RENEW,
            description=f'Renewed rental for "{rental.book_copy.book.title}"',
        )
        messages.success(request, f'Rental renewed until {rental.due_date}!')
        return back()

    return render(request, 'rentals/rental_renew_confirm.html', {'rental': rental})


@login_required
def my_rentals_view(request):
    """Member view of their own rentals."""
    rentals = Rental.objects.filter(member=request.user).select_related(
        'book_copy__book', 'book_copy__branch'
    )
    active = rentals.filter(status__in=['active', 'overdue'])
    history = rentals.filter(status__in=['returned', 'cancelled'])

    context = {
        'active_rentals': active,
        'pending_rentals': rentals.filter(status='pending'),
        'history': history,
    }
    return render(request, 'rentals/my_rentals.html', context)


@login_required
@transaction.atomic
def rental_request_view(request, copy_id):
    """Member requests to rent a specific book copy."""
    copy = get_object_or_404(
        BookCopy.objects.select_for_update(), pk=copy_id, status='available'
    )
    if not copy.book.can_user_access(request.user):
        messages.error(request, 'Your membership does not include this book.')
        return redirect('catalog:book_detail', slug=copy.book.slug)

    config = RentalConfig.objects.filter(
        branch=copy.branch
    ).first() or RentalConfig.objects.filter(branch=None).first()
    duration = config.default_duration_days if config else 14
    
    membership = getattr(request.user, 'active_membership', None)
    if not membership:
        messages.error(request, 'You need an active membership to rent physical books.')
        return redirect('catalog:book_detail', slug=copy.book.slug)
        
    duration += membership.plan.rental_days_bonus

    if request.method == 'POST':
        current_rentals = Rental.objects.filter(member=request.user, status__in=['active', 'pending', 'overdue']).count()
        if current_rentals >= membership.plan.max_physical_rentals:
            messages.error(request, f'You have reached your limit of {membership.plan.max_physical_rentals} physical rentals.')
            return redirect('catalog:book_detail', slug=copy.book.slug)
            
        rental = Rental.objects.create(
            member=request.user,
            book_copy=copy,
            due_date=timezone.now().date() + timedelta(days=duration),
            status=Rental.Status.PENDING,
        )
        copy.status = 'reserved'
        copy.save()
        messages.success(request, 'Rental request submitted! A librarian will approve it shortly.')
        return redirect('rentals:my_rentals')

    context = {
        'copy': copy,
        'duration': duration,
        'due_date': timezone.now().date() + timedelta(days=duration),
    }
    return render(request, 'rentals/rental_request.html', context)
