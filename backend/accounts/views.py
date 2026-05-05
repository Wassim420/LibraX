from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count, Sum
from django.utils import timezone
from django.core.paginator import Paginator
from django.http import JsonResponse

from .models import CustomUser, Profile, ActivityLog
from .forms import RegistrationForm, LoginForm, ProfileUpdateForm, StaffCreationForm, MemberSearchForm
from .decorators import staff_required, admin_required, super_admin_required


# ─── Authentication Views ───────────────────────────────────────

def get_home_url(user):
    """Helper to determine the correct home page based on user role."""
    if hasattr(user, 'role') and user.role in ['super_admin', 'library_admin', 'librarian']:
        return 'reports:dashboard'
    return 'accounts:profile'

def register_view(request):
    if request.user.is_authenticated:
        return redirect(get_home_url(request.user))
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to LibraX, {user.first_name}! Your account has been created.')
            return redirect(get_home_url(user))
    else:
        form = RegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect(get_home_url(request.user))
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            ActivityLog.objects.create(
                user=user,
                action=ActivityLog.ActionType.LOGIN,
                ip_address=request.META.get('REMOTE_ADDR'),
            )
            messages.success(request, f'Welcome back, {user.first_name}!')
            next_url = request.GET.get('next')
            if not next_url:
                next_url = get_home_url(user)
            return redirect(next_url)
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    if request.user.is_authenticated:
        ActivityLog.objects.create(
            user=request.user,
            action=ActivityLog.ActionType.LOGOUT,
            ip_address=request.META.get('REMOTE_ADDR'),
        )
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('public:home')


# ─── Profile Views ──────────────────────────────────────────────

@login_required
def profile_view(request):
    user = request.user
    profile, _ = Profile.objects.get_or_create(user=user)
    recent_activity = ActivityLog.objects.filter(user=user)[:10]
    context = {
        'profile_user': user,
        'profile': profile,
        'recent_activity': recent_activity,
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def profile_edit_view(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:profile')
    else:
        form = ProfileUpdateForm(instance=request.user)
    return render(request, 'accounts/profile_edit.html', {'form': form})


# ─── Member Management Views (Staff Only) ───────────────────────

@staff_required
def member_list_view(request):
    form = MemberSearchForm(request.GET)
    members = CustomUser.objects.all()

    q = request.GET.get('q', '')
    role = request.GET.get('role', '')
    status = request.GET.get('status', '')

    if q:
        members = members.filter(
            Q(first_name__icontains=q) |
            Q(last_name__icontains=q) |
            Q(email__icontains=q) |
            Q(library_id__icontains=q) |
            Q(username__icontains=q)
        )
    if role:
        members = members.filter(role=role)
    if status == 'active':
        members = members.filter(is_active=True)
    elif status == 'inactive':
        members = members.filter(is_active=False)

    members = members.annotate(
        rental_count=Count('rentals', filter=Q(rentals__status__in=['active', 'overdue']))
    ).order_by('-date_joined')

    paginator = Paginator(members, 20)
    page = request.GET.get('page', 1)
    members_page = paginator.get_page(page)

    context = {
        'members': members_page,
        'form': form,
        'total_members': CustomUser.objects.filter(role='member').count(),
        'active_members': CustomUser.objects.filter(role='member', is_active=True).count(),
    }
    return render(request, 'accounts/member_list.html', context)


@staff_required
def member_detail_view(request, pk):
    member = get_object_or_404(CustomUser, pk=pk)
    rentals = member.rentals.select_related('book_copy__book').order_by('-rental_date')[:10]
    activity = ActivityLog.objects.filter(user=member)[:15]
    context = {
        'member': member,
        'rentals': rentals,
        'activity': activity,
    }
    return render(request, 'accounts/member_detail.html', context)


@admin_required
def staff_create_view(request):
    if request.method == 'POST':
        form = StaffCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Staff member {user.get_full_name()} created successfully!')
            return redirect('accounts:member_list')
    else:
        form = StaffCreationForm()
    return render(request, 'accounts/staff_create.html', {'form': form})


@admin_required
def toggle_member_status(request, pk):
    member = get_object_or_404(CustomUser, pk=pk)
    member.is_active = not member.is_active
    member.save()
    status = 'activated' if member.is_active else 'deactivated'
    messages.success(request, f'{member.get_full_name()} has been {status}.')
    return redirect('accounts:member_detail', pk=pk)
