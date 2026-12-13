"""
Content models - Posts and categories.
"""
from django.db import models
from core.models import TimeStampedModel, StatusChoices


class Category(TimeStampedModel):
    """Content categories."""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    post_count = models.IntegerField(default=0)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class Post(TimeStampedModel):
    """Generated/scheduled/published posts."""
    DRAFT = 'draft'
    SCHEDULED = 'scheduled'
    PUBLISHED = 'published'
    FAILED = 'failed'
    CANCELLED = 'cancelled'

    STATUS_CHOICES = [
        (DRAFT, 'Draft'),
        (SCHEDULED, 'Scheduled'),
        (PUBLISHED, 'Published'),
        (FAILED, 'Failed'),
        (CANCELLED, 'Cancelled'),
    ]

    title = models.CharField(max_length=500)
    content = models.TextField()
    summary = models.TextField(blank=True, help_text='Short summary for previews')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    tags = models.JSONField(default=list, blank=True)
    hashtags = models.JSONField(default=list, blank=True)

    # Media
    image_url = models.URLField(blank=True, null=True)
    image_local_path = models.CharField(max_length=500, blank=True)
    image_prompt = models.TextField(blank=True, help_text='AI prompt used to generate image')

    # Source
    source_article = models.ForeignKey(
        'news.NewsArticle', on_delete=models.SET_NULL, null=True, blank=True
    )
    ai_provider_used = models.CharField(max_length=100, blank=True)
    ai_model_used = models.CharField(max_length=200, blank=True)

    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=DRAFT)
    telegram_message_id = models.BigIntegerField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)

    # Engagement
    views = models.IntegerField(default=0)
    reactions = models.IntegerField(default=0)
    comments_count = models.IntegerField(default=0)
    shares = models.IntegerField(default=0)

    # AI metadata
    generation_prompt = models.TextField(blank=True)
    generation_response = models.TextField(blank=True)
    quality_score = models.FloatField(null=True, blank=True)
    is_unique = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Post'
        verbose_name_plural = 'Posts'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', '-created_at']),
            models.Index(fields=['category', 'status']),
            models.Index(fields=['-published_at']),
        ]

    def __str__(self):
        return f"{self.title[:60]}... [{self.status}]"


class PostRevision(TimeStampedModel):
    """Track post edits and versions."""
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='revisions')
    version = models.IntegerField(default=1)
    title = models.CharField(max_length=500)
    content = models.TextField()
    change_reason = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ['-version']

    def __str__(self):
        return f"{self.post.title[:30]} v{self.version}"
