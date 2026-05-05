class RoleMiddleware:
    """Middleware to add role-checking shortcuts to request object."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            request.is_super_admin = request.user.role == 'super_admin' or request.user.is_superuser
            request.is_library_admin = request.user.role == 'library_admin'
            request.is_librarian = request.user.role == 'librarian'
            request.is_member = request.user.role == 'member'
            request.is_staff_user = request.user.role in ['super_admin', 'library_admin', 'librarian']
        else:
            request.is_super_admin = False
            request.is_library_admin = False
            request.is_librarian = False
            request.is_member = False
            request.is_staff_user = False
        return self.get_response(request)
