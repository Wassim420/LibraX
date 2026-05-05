from .base import *

DEBUG = True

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

# Email
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
