"""
Tests for News app.
"""
import pytest
from django.test import TestCase
from apps.news.models import NewsSource, NewsArticle
from apps.news.services import NewsService


class NewsSourceTest(TestCase):
    """Test News Source model."""

    def test_create_source(self):
        source = NewsSource.objects.create(
            name="TechCrunch",
            url="https://techcrunch.com/feed/",
            source_type="rss",
            category="technology",
            reliability_score=0.9,
        )
        self.assertEqual(source.name, "TechCrunch")
        self.assertTrue(source.is_active)

    def test_str_representation(self):
        source = NewsSource.objects.create(
            name="Hacker News",
            url="https://news.ycombinator.com/rss",
            source_type="rss",
            category="programming",
        )
        self.assertIn("Hacker News", str(source))


class NewsArticleTest(TestCase):
    """Test News Article model."""

    def setUp(self):
        self.source = NewsSource.objects.create(
            name="Test Source",
            url="https://test.com/rss",
            source_type="rss",
            category="technology",
        )

    def test_create_article(self):
        article = NewsArticle.objects.create(
            source=self.source,
            title="Test Article",
            summary="Test summary",
            url="https://test.com/article/1",
            category="technology",
        )
        self.assertEqual(article.title, "Test Article")
        self.assertFalse(article.is_used)

    def test_article_with_tags(self):
        article = NewsArticle.objects.create(
            source=self.source,
            title="Tagged Article",
            url="https://test.com/article/2",
            tags=["python", "django"],
        )
        self.assertEqual(len(article.tags), 2)


class NewsServiceTest(TestCase):
    """Test News Service."""

    def test_get_fresh_news(self):
        source = NewsSource.objects.create(
            name="Source",
            url="https://test.com/rss",
            source_type="rss",
            category="technology",
        )

        # Create used and unused articles
        NewsArticle.objects.create(
            source=source,
            title="Used Article",
            url="https://test.com/1",
            is_used=True,
        )
        NewsArticle.objects.create(
            source=source,
            title="Fresh Article",
            url="https://test.com/2",
            is_used=False,
        )

        fresh = NewsService.get_fresh_news()
        self.assertEqual(len(fresh), 1)
        self.assertEqual(fresh[0].title, "Fresh Article")
