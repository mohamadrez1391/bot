"""
News Celery tasks.
"""
from celery import shared_task
import logging

logger = logging.getLogger(__name__)


@shared_task(name='apps.news.tasks.fetch_all_news')
def fetch_all_news(category: str = None):
    """Fetch news from all active sources."""
    from .services import NewsService
    count = NewsService.fetch_all_news(category)
    return f"Fetched {count} new articles"


@shared_task
def fetch_category_news(category: str):
    """Fetch news for a specific category."""
    from .services import NewsService
    count = NewsService.fetch_all_news(category)
    return f"Fetched {count} new {category} articles"
