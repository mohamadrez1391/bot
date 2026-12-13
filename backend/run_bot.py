"""
Simple standalone scheduler - No Celery, No Redis needed!
Runs all scheduled tasks in the background.
"""
import os
import sys
import time
import threading
import logging
from datetime import datetime, timedelta
from pathlib import Path

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, Path(__file__).resolve().parent)

import django
django.setup()

from django.utils import timezone

logging.basicConfig(
    level=logging.INFO,
    format='{asctime} {levelname} {message}',
    style='{',
)
logger = logging.getLogger(__name__)


class SimpleScheduler:
    """Simple scheduler that runs tasks without Celery."""

    def __init__(self):
        self.running = False
        self.tasks = {}
        self.last_run = {}

    def add_task(self, name, func, interval_minutes=60):
        """Add a recurring task."""
        self.tasks[name] = {
            'func': func,
            'interval': interval_minutes,
        }
        logger.info(f"Added task: {name} (every {interval_minutes} min)")

    def run_task(self, name):
        """Run a single task."""
        try:
            logger.info(f"Running task: {name}")
            self.tasks[name]['func']()
            self.last_run[name] = timezone.now()
            logger.info(f"Completed task: {name}")
        except Exception as e:
            logger.error(f"Error in task {name}: {e}")

    def start(self):
        """Start the scheduler loop."""
        self.running = True
        logger.info("Scheduler started!")

        while self.running:
            now = timezone.now()

            for name, task in self.tasks.items():
                last = self.last_run.get(name)
                interval = timedelta(minutes=task['interval'])

                if last is None or (now - last) >= interval:
                    # Run in a separate thread
                    thread = threading.Thread(target=self.run_task, args=(name,))
                    thread.daemon = True
                    thread.start()

            time.sleep(60)  # Check every minute

    def stop(self):
        """Stop the scheduler."""
        self.running = False
        logger.info("Scheduler stopped!")


def fetch_news_task():
    """Fetch news from all sources."""
    from apps.news.services import NewsService
    count = NewsService.fetch_all_news()
    logger.info(f"Fetched {count} new articles")


def generate_content_task():
    """Generate daily content."""
    from apps.content.services import ContentService
    import asyncio

    service = ContentService()
    post = asyncio.run(service.generate_post_from_news())
    if post:
        logger.info(f"Generated post: {post.title[:50]}")


def publish_scheduled_task():
    """Publish any due scheduled posts."""
    from apps.content.services import ContentService
    from apps.scheduler.models import Schedule
    import asyncio

    service = ContentService()
    now = timezone.now()

    due = Schedule.objects.filter(
        status='pending',
        scheduled_at__lte=now,
        post__status='scheduled',
    )

    for schedule in due:
        try:
            success = asyncio.run(service.publish_post(schedule.post))
            schedule.status = 'completed' if success else 'failed'
            schedule.completed_at = now
            schedule.save()
        except Exception as e:
            logger.error(f"Error publishing: {e}")


def update_analytics_task():
    """Update analytics."""
    from apps.content.models import Post
    from apps.telegram.services import TelegramBotService
    import asyncio

    service = TelegramBotService()
    posts = Post.objects.filter(status='published')[:10]

    for post in posts:
        if post.telegram_message_id:
            views = asyncio.run(service.get_message_views(
                os.getenv('CHANNEL_ID', '@M_KH_Digit'),
                post.telegram_message_id
            ))
            if views:
                post.views = views
                post.save(update_fields=['views'])


def reply_comments_task():
    """Reply to pending comments."""
    from apps.comments.services import CommentService
    import asyncio

    service = CommentService()
    count = asyncio.run(service.reply_to_pending_comments())
    if count > 0:
        logger.info(f"Replied to {count} comments")


def main():
    """Main entry point."""
    logger.info("=" * 50)
    logger.info("Telegram Bot - Simple Scheduler Starting")
    logger.info("=" * 50)

    scheduler = SimpleScheduler()

    # Add tasks
    scheduler.add_task('fetch_news', fetch_news_task, interval_minutes=60)
    scheduler.add_task('publish_posts', publish_scheduled_task, interval_minutes=5)
    scheduler.add_task('reply_comments', reply_comments_task, interval_minutes=15)

    # Generate content once daily at 8 AM
    def check_generate_content():
        now = datetime.now()
        if now.hour == 8 and now.minute < 5:
            generate_content_task()

    scheduler.add_task('generate_content', check_generate_content, interval_minutes=5)

    # Update analytics at 11 PM
    def check_analytics():
        now = datetime.now()
        if now.hour == 23 and now.minute < 5:
            update_analytics_task()

    scheduler.add_task('update_analytics', check_analytics, interval_minutes=5)

    logger.info("All tasks registered. Starting scheduler...")
    logger.info("Press Ctrl+C to stop")

    try:
        scheduler.start()
    except KeyboardInterrupt:
        scheduler.stop()
        logger.info("Goodbye!")


if __name__ == '__main__':
    main()
