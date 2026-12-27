from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone

from accounts.params import int_param
from .models import Notification, NotificationPreference


@login_required
def notification_list_view(request):
    notifications = Notification.objects.filter(user=request.user)
    unread = notifications.filter(is_read=False)
    context = {
        'notifications': notifications[:50],
        'unread_count': unread.count(),
    }
    return render(request, 'notifications/list.html', context)


@login_required
def mark_read_view(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.is_read = True
    notification.read_at = timezone.now()
    notification.save()
    if notification.action_url:
        return redirect(notification.action_url)
    return redirect('notifications:list')


@login_required
def mark_all_read_view(request):
    if request.method == 'POST':
        Notification.objects.filter(
            user=request.user, is_read=False
        ).update(is_read=True, read_at=timezone.now())
    return redirect('notifications:list')


@login_required
def notification_preferences_view(request):
    prefs, _ = NotificationPreference.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        prefs.email_rental_due = request.POST.get('email_rental_due') == 'on'
        prefs.email_overdue = request.POST.get('email_overdue') == 'on'
        prefs.email_reservation = request.POST.get('email_reservation') == 'on'
        prefs.email_membership = request.POST.get('email_membership') == 'on'
        prefs.in_app_enabled = request.POST.get('in_app_enabled') == 'on'
        prefs.reminder_days_before_due = int_param(
            request.POST.get('reminder_days'), default=3, maximum=60
        )
        prefs.save()
        return redirect('notifications:preferences')
    return render(request, 'notifications/preferences.html', {'prefs': prefs})


@login_required
def notifications_api(request):
    """AJAX endpoint for notification bell dropdown."""
    notifications = Notification.objects.filter(
        user=request.user, is_read=False
    )[:10]
    data = [{
        'id': n.pk,
        'title': n.title,
        'message': n.message[:100],
        'type': n.notification_type,
        'icon': n.icon,
        'url': n.action_url,
        'time': n.created_at.strftime('%b %d, %H:%M'),
    } for n in notifications]
    return JsonResponse({'notifications': data, 'count': notifications.count()})
