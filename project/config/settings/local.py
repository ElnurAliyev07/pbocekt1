from .base import *

import os

DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1']

CORS_ALLOWED_ORIGINS = [
    'http://localhost:3000',
]

CSRF_TRUSTED_ORIGINS = [
    'http://localhost:3000',
]


MIDDLEWARE += [
    # "django_browser_reload.middleware.BrowserReloadMiddleware",
]

INSTALLED_APPS += [
    'django_browser_reload'
]


DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_APP'),
        'USER': os.getenv('DB_USER'),
        'PASSWORD': os.getenv('DB_PASSWORD'),
        'HOST': os.getenv("DB_HOST"),
        'PORT': os.getenv("DB_PORT"),
    }
}
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"


# EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

#SETTINGS FOR CELERY
CELERY_RESULT_BACKEND = 'django-db'
CELERY_BROKER_URL='redis://localhost:6379/0'
CELERY_ACCEPT_CONTENT=['application/json']
CELERY_RESULT_SERIALIZER='json'
CELERY_TASK_SERIALIZER='json'

CELERY_BEAT_SCHEDULER='django_celery_beat.schedulers:DatabaseScheduler'


FRONTEND_URL = 'http://localhost:3000'

SITE_URL = "http://localhost:8000"

MEDIA_SITE_URL = 'http://localhost:8000'



INSTAGRAM_APP_ID = "488174947154076"

INSTAGRAM_APP_SECRET = "29421b7feee2d633c3c71fa480e8a6e0"


INSTAGRAM_REDIRECT_URI = "http://localhost:3000/instagram/callback"


SESSION_COOKIE_SECURE = False  # Prod'da True olmalı
CSRF_COOKIE_SECURE = False     # Prod'da True olmalı
SESSION_COOKIE_SAMESITE = 'Lax'  # 'None' ise Secure zorunludur