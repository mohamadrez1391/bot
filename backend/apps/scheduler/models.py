"""
Scheduler models.
"""
from django.db import models
from core.models import TimeStampedModel


class ScheduleConfig(TimeStampedModel):
    """Global scheduling configuration."""
    daily_post_count = models.IntegerField(default=2)
    post_times = models.JSONField(default=list, help_text='List of HH:MM times')
    ai_provider = models.CharField(max_length=50, default='openrouter')
    image_provider = models.CharField(max_length=50, default='openai')
    language = models.CharField(max_length=10, default='en')
    tone = models.CharField(max_length=50, default='professional', choices=[
        ('professional', 'Professional'),
        ('casual', 'Casual'),
        ('informative', 'Informative'),
        ('engaging', 'Engaging'),
    ])
    categories = models.JSONField(default=list)
    auto_reply_comments = models.BooleanField(default=True)
    auto_publish = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Schedule Config'
        verbose_name_plural = 'Schedule Config'

    def __str__(self):
        return f"Config: {self.daily_post_count} posts/day at {self.post_times}"


class Schedule(TimeStampedModel):
    """Individual post schedules."""
    PENDING = 'pending'
    COMPLETED = 'completed'
    FAILED = 'failed'
    CANCELLED = 'cancelled'

    STATUS_CHOICES = [
        (PENDING, 'Pending'),
        (COMPLETED, 'Completed'),
        (FAILED, 'Failed'),
        (CANCELLED, 'Cancelled'),
    ]

    post = models.ForeignKey('content.Post', on_delete=models.CASCADE, related_name='schedules')
    scheduled_at = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=PENDING)
    completed_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    retry_count = models.IntegerField(default=0)
    max_retries = models.IntegerField(default=3)

    class Meta:
        verbose_name = 'Schedule'
        verbose_name_plural = 'Schedules'
        ordering = ['scheduled_at']
        indexes = [
            models.Index(fields=['status', 'scheduled_at']),
        ]

    def __str__(self):
        return f"Schedule for {self.post.title[:30]} at {self.scheduled_at}"


class ScheduleOverride(TimeStampedModel):
    """Temporary schedule overrides (pause/resume)."""
    is_paused = models.BooleanField(default=False)
    reason = models.CharField(max_length=200, blank=True)
    paused_at = models.DateTimeField(null=True, blank=True)
    resume_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Schedule Override'
        verbose_name_plural = 'Schedule Overrides'

    def __str__(self):
        return f"{'Paused' if self.is_paused else 'Active'}: {self.reason}"
