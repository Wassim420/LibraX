from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.core.exceptions import PermissionDenied


def role_required(*roles):
    """Decorator that checks if user has one of the specified roles."""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Please log in to access this page.')
                return redirect('accounts:login')
            if request.user.role not in roles and not request.user.is_superuser:
                raise PermissionDenied("You don't have permission to access this page.")
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def staff_required(view_func):
    """Decorator for views requiring any staff role."""
    return role_required('super_admin', 'library_admin', 'librarian')(view_func)


def admin_required(view_func):
    """Decorator for views requiring admin role."""
    return role_required('super_admin', 'library_admin')(view_func)


def super_admin_required(view_func):
    """Decorator for views requiring super admin role."""
    return role_required('super_admin')(view_func)
