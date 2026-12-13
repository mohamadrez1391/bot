"""
Analytics models.
"""
from django.db import models
from core.models import TimeStampedModel


class PostAnalytics(TimeStampedModel):
    """Analytics for each post."""
    post = models.OneToOneField('content.Post', on_delete=models.CASCADE, related_name='analytics')
    views = models.IntegerField(default=0)
    reactions = models.IntegerField(default=0)
    comments = models.IntegerField(default=0)
    shares = models.IntegerField(default=0
    )
    engagement_rate = models.FloatField(default=0)
    reach = models.IntegerField(default=0)
    impressions = models.IntegerField(default=0)
    click_through_rate = models.FloatField(default=0)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Post Analytics'
        verbose_name_plural = 'Post Analytics'
        ordering = ['-last_updated']

    def __str__(self):
        return f"Analytics for: {self.post.title[:50]}"

    def calculate_engagement_rate(self):
        """Calculate engagement rate."""
        if self.views > 0:
            engagement = (self.reactions + self.comments + self.shares) / self.views * 100
            self.engagement_rate = round(engagement, 2)
            self.save(update_fields=['engagement_rate'])
        return self.engagement_rate


class ChannelAnalytics(TimeStampedModel):
    """Daily channel-wide analytics."""
    date = models.DateField(unique=True)
    subscriber_count = models.IntegerField(default=0)
    subscriber_growth = models.IntegerField(default=0)
    total_views = models.IntegerField(default=0)
    total_reactions = models.IntegerField(default=0)
    total_comments = models.IntegerField(default=0)
    total_shares = models.IntegerField(default=0)
    posts_published = models.IntegerField(default=0)
    avg_engagement_rate = models.FloatField(default=0)
    top_post_id = models.IntegerField(null=True, blank=True)

    class Meta:
        verbose_name = 'Channel Analytics'
        verbose_name_plural = 'Channel Analytics'
        ordering = ['-date']

    def __str__(self):
        return f"Channel stats for {self.date}"


class PerformanceReport(TimeStampedModel):
    """Weekly/monthly performance reports."""
    PERIOD_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
    ]

    period_type = models.CharField(max_length=20, choices=PERIOD_CHOICES)
    start_date = models.DateField()
    end_date = models.DateField()
    summary = models.TextField()
    highlights = models.JSONField(default=list)
    improvements = models.JSONField(default=list)
    metrics = models.JSONField(default=dict)
    ai_analysis = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Performance Report'
        verbose_name_plural = 'Performance Reports'
        ordering = ['-start_date']

    def __str__(self):
        return f"{self.period_type} report: {self.start_date} to {self.end_date}"
