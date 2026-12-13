"""
News service layer - fetching and processing news.
"""
import logging
from typing import List, Optional
from datetime import timedelta
from django.utils import timezone
from django.db import transaction

import httpx
import feedparser

from .models import NewsSource, NewsArticle

logger = logging.getLogger(__name__)


class NewsService:
    """Service for fetching and managing news."""

    @staticmethod
    def get_active_sources(category: Optional[str] = None) -> List[NewsSource]:
        """Get all active news sources, optionally filtered by category."""
        qs = NewsSource.objects.filter(is_active=True)
        if category:
            qs = qs.filter(category=category)
        return list(qs)

    @staticmethod
    @transaction.atomic
    def save_article(source: NewsSource, article_data: dict) -> Optional[NewsArticle]:
        """Save a news article, avoiding duplicates."""
        url = article_data.get('url')
        if not url:
            return None

        # Check for duplicate
        if NewsArticle.objects.filter(url=url).exists():
            logger.debug(f"Article already exists: {url}")
            return None

        article = NewsArticle.objects.create(
            source=source,
            title=article_data.get('title', ''),
            summary=article_data.get('summary', ''),
            content=article_data.get('content', ''),
            url=url,
            image_url=article_data.get('image_url'),
            category=source.category,
            tags=article_data.get('tags', []),
            language=article_data.get('language', 'en'),
            reliability_score=source.reliability_score,
        )
        logger.info(f"Saved new article: {article.title[:50]}")
        return article

    @staticmethod
    def fetch_rss_feed(source: NewsSource) -> List[dict]:
        """Fetch articles from an RSS feed."""
        articles = []
        try:
            feed = feedparser.parse(source.url)
            for entry in feed.entries[:20]:  # Last 20 entries
                article_data = {
                    'title': entry.get('title', ''),
                    'summary': entry.get('summary', ''),
                    'content': entry.get('content', [{}])[0].get('value', '') if entry.get('content') else '',
                    'url': entry.get('link', ''),
                    'image_url': (
                        entry.get('media_content', [{}])[0].get('url', '')
                        if entry.get('media_content')
                        else entry.get('media_thumbnail', [{}])[0].get('url', '') if entry.get('media_thumbnail') else None
                    ),
                    'tags': [t.get('term', '') for t in entry.get('tags', [])],
                    'language': entry.get('language', 'en'),
                }
                if article_data['url']:
                    articles.append(article_data)
        except Exception as e:
            logger.error(f"Error fetching RSS feed {source.url}: {e}")
        return articles

    @staticmethod
    def fetch_api_news(source: NewsSource) -> List[dict]:
        """Fetch news from an API source."""
        articles = []
        try:
            response = httpx.get(source.url, timeout=30)
            response.raise_for_status()
            data = response.json()

            # Adapt to common API formats
            items = data.get('articles', data.get('items', data.get('results', [])))
            for item in items[:20]:
                article_data = {
                    'title': item.get('title', ''),
                    'summary': item.get('description', item.get('summary', '')),
                    'content': item.get('content', ''),
                    'url': item.get('url', item.get('link', '')),
                    'image_url': item.get('urlToImage', item.get('image', None)),
                    'tags': item.get('tags', []),
                    'language': item.get('language', 'en'),
                }
                if article_data['url']:
                    articles.append(article_data)
        except Exception as e:
            logger.error(f"Error fetching API news from {source.url}: {e}")
        return articles

    @staticmethod
    def fetch_all_news(category: Optional[str] = None) -> int:
        """Fetch news from all active sources. Returns count of new articles."""
        sources = NewsService.get_active_sources(category)
        total_new = 0

        for source in sources:
            try:
                if source.source_type == 'rss':
                    articles_data = NewsService.fetch_rss_feed(source)
                elif source.source_type == 'api':
                    articles_data = NewsService.fetch_api_news(source)
                else:
                    logger.warning(f"Unsupported source type: {source.source_type}")
                    continue

                for article_data in articles_data:
                    article = NewsService.save_article(source, article_data)
                    if article:
                        total_new += 1

                source.last_fetched = timezone.now()
                source.save(update_fields=['last_fetched'])

            except Exception as e:
                logger.error(f"Error fetching from source {source.name}: {e}")

        logger.info(f"Fetched {total_new} new articles from {len(sources)} sources")
        return total_new

    @staticmethod
    def get_fresh_news(category: Optional[str] = None, limit: int = 10) -> List[NewsArticle]:
        """Get recent unused news articles."""
        qs = NewsArticle.objects.filter(is_used=False)
        if category:
            qs = qs.filter(category=category)
        return list(qs.order_by('-fetched_at')[:limit])

    @staticmethod
    def mark_as_used(article_ids: List[int]):
        """Mark articles as used."""
        NewsArticle.objects.filter(id__in=article_ids).update(
            is_used=True,
            used_at=timezone.now()
        )
