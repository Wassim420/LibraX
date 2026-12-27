import os

from django.core.exceptions import ImproperlyConfigured

from .base import *

DEBUG = False

if not os.environ.get('SECRET_KEY'):
    raise ImproperlyConfigured('Set the SECRET_KEY environment variable in production.')

# Requires HTTPS. Set SECURE_PROXY_SSL_HEADER too if TLS ends at a proxy.
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# In production, use a real email backend
# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
# EMAIL_HOST = 'smtp.gmail.com'
# EMAIL_PORT = 587
# EMAIL_USE_TLS = True
# EMAIL_HOST_USER = os.environ['EMAIL_HOST_USER']
# EMAIL_HOST_PASSWORD = os.environ['EMAIL_HOST_PASSWORD']
