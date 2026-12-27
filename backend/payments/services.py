from django.db.models import Sum

from .models import Payment

FINE_TYPES = [
    Payment.PaymentType.FINE,
    Payment.PaymentType.DAMAGE,
    Payment.PaymentType.LOST,
]


def sync_fine_payment(rental, total):
    """
    Make the rental's pending payment match what is still owed out of `total`.

    Returns the pending payment, or None when nothing is owed.
    """
    payments = Payment.objects.filter(related_rental=rental, payment_type__in=FINE_TYPES)
    paid = payments.filter(
        status=Payment.Status.COMPLETED
    ).aggregate(total=Sum('amount'))['total'] or 0
    owed = total - paid
    if owed <= 0:
        return None

    payment = payments.filter(status=Payment.Status.PENDING).first()
    if payment is None:
        payment = Payment(
            user=rental.member,
            related_rental=rental,
            payment_type=Payment.PaymentType.FINE,
            description=f'Fine for: {rental.book_copy.book.title}',
        )
    payment.amount = owed
    payment.save()
    return payment
