import os

from .base import *

import sentry_sdk

sentry_sdk.init(
    dsn="https://38a7a568c9506ba5aa9c69d6a7c2215a@o4508778504388609.ingest.de.sentry.io/4508778506158160",
    # Add data like request headers and IP for users,
    # see https://docs.sentry.io/platforms/python/data-management/data-collected/ for more info
    send_default_pii=True,
)


DEBUG = False


ALLOWED_HOSTS = ["2024.taskfries.com", ".taskfries.com", "localhost", 'mediamarketinq.az', '.mediamarketinq.az', "x7q3p.mediamarketinq.az"]

# Security settings for HTTPS
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
USE_X_FORWARDED_HOST = True
SECURE_SSL_REDIRECT = False  # Nginx handles this

CORS_ALLOWED_ORIGINS = [
    "https://mediamarketinq.az",
    "https://x7q3p.mediamarketinq.az",
    "https://taskfries.com",
    "https://2024.taskfries.com",
    "http://localhost:3000",  # local frontend development
]

CSRF_TRUSTED_ORIGINS = [
    "https://mediamarketinq.az",
    "https://x7q3p.mediamarketinq.az",
    "https://taskfries.com",
    "https://2024.taskfries.com",
    "http://localhost:3000",  # local frontend development
]


SECURE_COOKIE = True  # cookie'ler sadece HTTPS üzerinden gelsin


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


# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.sqlite3',
#         'NAME': BASE_DIR / 'db.sqlite3',
#     }
# }
# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'

# DEFAULT_FROM_EMAIL = None
# EMAIL_HOST = None
# EMAIL_PORT = None
# EMAIL_HOST_USER = None
# EMAIL_HOST_PASSWORD = None
# EMAIL_USE_TLS = None

#SETTINGS FOR CELERY
CELERY_RESULT_BACKEND = 'django-db'
CELERY_BROKER_URL='redis://localhost:6379/0'
CELERY_ACCEPT_CONTENT=['application/json']
CELERY_RESULT_SERIALIZER='json'
CELERY_TASK_SERIALIZER='json'

CELERY_BEAT_SCHEDULER='django_celery_beat.schedulers:DatabaseScheduler'

FRONTEND_URL = 'https://mediamarketinq.az'

# Cloudflare Flexible SSL kullanıldığı için HTTPS URL'leri kullanıyoruz
SITE_URL = "https://x7q3p.mediamarketinq.az"

MEDIA_SITE_URL = "https://x7q3p.mediamarketinq.az"


INSTAGRAM_APP_ID = "488174947154076"

INSTAGRAM_APP_SECRET = "29421b7feee2d633c3c71fa480e8a6e0"


INSTAGRAM_REDIRECT_URI = "https://mediamarketinq.az/instagram/callback"


LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': 'error.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'ERROR',
            'propagate': True,
        },
    },
}
