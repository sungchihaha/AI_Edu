from .base import *  # noqa: F403, F401

DEBUG = True

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# WAGTAILADMIN_BASE_URL (renamed from BASE_URL in Wagtail 3.0) required for notification emails
WAGTAILADMIN_BASE_URL = 'http://localhost:8000'

ALLOWED_HOSTS = ['*']
