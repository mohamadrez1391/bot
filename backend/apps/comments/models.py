"""
Comments models.
"""
from django.db import models
from core.models import TimeStampedModel


class Comment(TimeStampedModel):
    """User comments on posts."""
    post = models.ForeignKey('content.Post', on_delete=models.CASCADE, related_name='comments')
    telegram_message_id = models.BigIntegerField()
    user_id = models.BigIntegerField()
    username = models.CharField(max_length=200, blank=True)
    user_display_name = models.CharField(max_length=200, blank=True)
    text = models.TextField()
    language = models.CharField(max_length=10, default='en')

    # Reply tracking
    is_replied = models.BooleanField(default=False)
    reply_message_id = models.BigIntegerField(null=True, blank=True)
    reply_text = models.TextField(blank=True)
    replied_at = models.DateTimeField(null=True, blank=True)

    # Analysis
    sentiment = models.CharField(max_length=20, blank=True, choices=[
        ('positive', 'Positive'),
        ('neutral', 'Neutral'),
        ('negative', 'Negative'),
    ])
    intent = models.CharField(max_length=50, blank=True, choices=[
        ('question', 'Question'),
        ('feedback', 'Feedback'),
        ('complaint', 'Complaint'),
        ('suggestion', 'Suggestion'),
        ('other', 'Other'),
    ])

    class Meta:
        verbose_name = 'Comment'
        verbose_name_plural = 'Comments'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['post', '-created_at']),
            models.Index(fields=['is_replied']),
        ]

    def __str__(self):
        return f"{self.username}: {self.text[:50]}"


class CommentPolicy(TimeStampedModel):
    """Rules for auto-replying to comments."""
    keyword = models.CharField(max_length=200, blank=True)
    pattern = models.CharField(max_length=500, blank=True, help_text='Regex pattern')
    response_template = models.TextField()
    priority = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    use_ai = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Comment Policy'
        verbose_name_plural = 'Comment Policies'
        ordering = ['-priority']

    def __str__(self):
        return f"Policy: {self.keyword or self.pattern}"
