from .base import *

DEBUG = False

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'dbmylib',
        'USER': 'root',
        'PASSWORD': 'wassim',
        'HOST': 'localhost',
        'PORT': '3308',
    }
}

# In production, use a real email backend
# EMAIL_BACKEND = 'django.core.mail.backends.smtp.SmtpEmailBackend'
# EMAIL_HOST = 'smtp.gmail.com'
# EMAIL_PORT = 587
# EMAIL_USE_TLS = True
# EMAIL_HOST_USER = ''
# EMAIL_HOST_PASSWORD = ''
