from __future__ import absolute_import, unicode_literals
import os

from celery import Celery
from celery.schedules import crontab

from django.conf import settings

from dotenv import load_dotenv

load_dotenv()  # take environment variables from .env.


os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')

app = Celery('settings')
app.conf.enable_utc = False

app.config_from_object(settings, namespace='CELERY')

app.autodiscover_tasks()

@app.task(bind=True)
def debug_task(self):
    print(f"Request: {self.request!r}")


app.conf.beat_schedule = {
    "check_and_publish_posts_every_minute": {
        "task": "apps.reserve.tasks.publish_scheduled_posts.publish_scheduled_posts",
        "schedule": crontab(minute="*"),  # Her dakika çalıştır
    },
}