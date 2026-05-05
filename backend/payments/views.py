from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.core.paginator import Paginator

from .models import Payment, Invoice
from accounts.decorators import staff_required, admin_required


@login_required
def my_payments_view(request):
    """Member's payment history."""
    payments = Payment.objects.filter(user=request.user).order_by('-created_at')
    total_paid = sum(p.amount for p in payments.filter(status='completed'))
    total_pending = sum(p.amount for p in payments.filter(status='pending'))
    context = {
        'payments': payments,
        'total_paid': total_paid,
        'total_pending': total_pending,
    }
    return render(request, 'payments/my_payments.html', context)


@login_required
def pay_fine_view(request, payment_id):
    """Process a fine payment."""
    payment = get_object_or_404(Payment, pk=payment_id, user=request.user, status='pending')
    if request.method == 'POST':
        # Simulate payment processing
        payment.status = Payment.Status.COMPLETED
        payment.completed_at = timezone.now()
        payment.save()

        # Mark rental fine as paid
        if payment.related_rental:
            payment.related_rental.fine_paid = True
            payment.related_rental.save()

        # Create invoice
        Invoice.objects.create(payment=payment)

        messages.success(request, f'Payment of {payment.amount} MAD completed!')
        return redirect('payments:my_payments')

    return render(request, 'payments/pay_fine.html', {'payment': payment})


@admin_required
def payment_admin_view(request):
    """Admin view of all payments."""
    payments = Payment.objects.select_related('user').order_by('-created_at')

    status = request.GET.get('status', '')
    ptype = request.GET.get('type', '')
    if status:
        payments = payments.filter(status=status)
    if ptype:
        payments = payments.filter(payment_type=ptype)

    paginator = Paginator(payments, 25)
    page = request.GET.get('page', 1)
    payments_page = paginator.get_page(page)

    from django.db.models import Sum
    total_revenue = Payment.objects.filter(status='completed').aggregate(
        total=Sum('amount')
    )['total'] or 0

    context = {
        'payments': payments_page,
        'total_revenue': total_revenue,
        'status_choices': Payment.Status.choices,
        'type_choices': Payment.PaymentType.choices,
    }
    return render(request, 'payments/admin_list.html', context)


@staff_required
def create_fine_payment(request, rental_id):
    """Create a fine payment for a rental."""
    from rentals.models import Rental
    rental = get_object_or_404(Rental, pk=rental_id)
    fine = rental.calculate_fine()
    if fine <= 0:
        messages.info(request, 'No fine for this rental.')
        return redirect('rentals:detail', pk=rental_id)

    payment, created = Payment.objects.get_or_create(
        user=rental.member,
        related_rental=rental,
        payment_type='fine',
        status='pending',
        defaults={'amount': fine, 'description': f'Late fine for: {rental.book_copy.book.title}'}
    )
    if not created:
        payment.amount = fine
        payment.save()

    messages.success(request, f'Fine of {fine} MAD created for {rental.member.get_full_name()}.')
    return redirect('rentals:detail', pk=rental_id)
