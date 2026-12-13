"""
News models - News sources and articles.
"""
from django.db import models
from core.models import TimeStampedModel, StatusChoices


class NewsSource(TimeStampedModel):
    """External news source configuration."""
    name = models.CharField(max_length=200)
    url = models.URLField()
    source_type = models.CharField(max_length=50, choices=[
        ('rss', 'RSS Feed'),
        ('api', 'API'),
        ('web_scrape', 'Web Scraping'),
    ])
    category = models.CharField(max_length=100, choices=[
        ('technology', 'Technology'),
        ('ai', 'AI'),
        ('programming', 'Programming'),
        ('django', 'Django'),
        ('python', 'Python'),
        ('react', 'React'),
        ('security', 'Security'),
        ('gaming', 'Gaming'),
        ('startup', 'Startup'),
        ('tools', 'Tools'),
        ('fastapi', 'FastAPI'),
    ])
    is_active = models.BooleanField(default=True)
    reliability_score = models.FloatField(default=0.8, help_text='0.0 to 1.0')
    last_fetched = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'News Source'
        verbose_name_plural = 'News Sources'
        ordering = ['-reliability_score']

    def __str__(self):
        return f"{self.name} ({self.category})"


class NewsArticle(TimeStampedModel):
    """Fetched news articles."""
    source = models.ForeignKey(NewsSource, on_delete=models.CASCADE, related_name='articles')
    title = models.CharField(max_length=500)
    summary = models.TextField(blank=True)
    content = models.TextField(blank=True)
    url = models.URLField(unique=True)
    image_url = models.URLField(blank=True, null=True)
    category = models.CharField(max_length=100)
    tags = models.JSONField(default=list, blank=True)
    language = models.CharField(max_length=10, default='en')
    is_used = models.BooleanField(default=False)
    used_at = models.DateTimeField(null=True, blank=True)
    reliability_score = models.FloatField(default=0.0)
    fetched_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'News Article'
        verbose_name_plural = 'News Articles'
        ordering = ['-fetched_at']
        indexes = [
            models.Index(fields=['category', '-fetched_at']),
            models.Index(fields=['is_used', '-fetched_at']),
        ]

    def __str__(self):
        return self.title[:100]
