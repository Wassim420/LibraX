from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta

from .models import MembershipPlan, Membership
from accounts.decorators import staff_required, admin_required


def plans_view(request):
    """Display available membership plans."""
    plans = MembershipPlan.objects.filter(is_active=True).order_by('sort_order')
    current_membership = None
    if request.user.is_authenticated:
        current_membership = Membership.objects.filter(
            user=request.user, is_active=True, end_date__gte=timezone.now().date()
        ).first()
    context = {
        'plans': plans,
        'current_membership': current_membership,
    }
    return render(request, 'memberships/plans.html', context)


@login_required
def subscribe_view(request, plan_id):
    """Subscribe to a membership plan."""
    plan = get_object_or_404(MembershipPlan, pk=plan_id, is_active=True)

    # Check if already has active membership
    existing = Membership.objects.filter(
        user=request.user, is_active=True, end_date__gte=timezone.now().date()
    ).first()

    if request.method == 'POST':
        billing = request.POST.get('billing', 'monthly')
        if existing:
            existing.is_active = False
            existing.save()

        start_date = timezone.now().date()
        end_date = start_date + timedelta(days=30 if billing == 'monthly' else 365)

        membership = Membership.objects.create(
            user=request.user,
            plan=plan,
            start_date=start_date,
            end_date=end_date,
            is_active=True,
            auto_renew=request.POST.get('auto_renew') == 'on',
        )

        # Create payment record
        from payments.models import Payment
        amount = plan.price_monthly if billing == 'monthly' else plan.price_yearly
        if amount > 0:
            Payment.objects.create(
                user=request.user,
                payment_type='membership',
                amount=amount,
                status='completed',
                related_membership=membership,
            )

        messages.success(request, f'Successfully subscribed to {plan.name}!')
        return redirect('memberships:my_membership')

    context = {
        'plan': plan,
        'existing': existing,
    }
    return render(request, 'memberships/subscribe.html', context)


@login_required
def my_membership_view(request):
    """View current membership details."""
    membership = Membership.objects.filter(
        user=request.user, is_active=True
    ).select_related('plan').first()

    history = Membership.objects.filter(
        user=request.user
    ).select_related('plan').order_by('-created_at')

    context = {
        'membership': membership,
        'history': history,
    }
    return render(request, 'memberships/my_membership.html', context)


@login_required
def cancel_membership_view(request):
    """Cancel current membership."""
    membership = get_object_or_404(
        Membership, user=request.user, is_active=True
    )
    if request.method == 'POST':
        membership.auto_renew = False
        membership.save()
        messages.info(request, 'Your membership will not renew. It remains active until the end date.')
        return redirect('memberships:my_membership')
    return render(request, 'memberships/cancel_confirm.html', {'membership': membership})


@admin_required
def membership_admin_view(request):
    """Admin view of all memberships."""
    memberships = Membership.objects.select_related('user', 'plan').order_by('-created_at')
    active_count = memberships.filter(is_active=True).count()
    context = {
        'memberships': memberships,
        'active_count': active_count,
        'plans': MembershipPlan.objects.all(),
    }
    return render(request, 'memberships/admin_list.html', context)
