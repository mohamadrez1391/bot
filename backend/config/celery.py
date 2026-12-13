"""
Celery configuration for Telegram Bot project.
Uses in-memory broker - no Redis needed!
"""
import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('telegram_bot')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    print(f'Request: {self.request!r}')


# Periodic task schedule
app.conf.beat_schedule = {
    'fetch-news-every-hour': {
        'task': 'apps.news.tasks.fetch_all_news',
        'schedule': crontab(minute=0),  # Every hour
    },
    'generate-daily-content': {
        'task': 'apps.content.tasks.generate_daily_content',
        'schedule': crontab(hour='8', minute='0'),  # 8 AM daily
    },
    'publish-scheduled-posts': {
        'task': 'apps.content.tasks.check_and_publish',
        'schedule': crontab(minute='*/5'),  # Every 5 minutes
    },
    'update-analytics-daily': {
        'task': 'apps.analytics.tasks.update_all_analytics',
        'schedule': crontab(hour='23', minute='0'),  # 11 PM daily
    },
    'cleanup-old-logs-weekly': {
        'task': 'core.tasks.cleanup_old_logs',
        'schedule': crontab(hour='2', minute='0', day_of_week=1),  # Monday 2 AM
    },
}
