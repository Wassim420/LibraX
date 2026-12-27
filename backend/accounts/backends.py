from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend


class EmailBackend(ModelBackend):
    """Let users sign in with their email address instead of their username."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        if not username or password is None or '@' not in username:
            return None
        # Emails are not unique in the database, so refuse ambiguous matches.
        matches = list(get_user_model().objects.filter(email__iexact=username)[:2])
        if len(matches) != 1:
            return None
        user = matches[0]
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
