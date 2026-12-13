"""
Telegram app models.
"""
from django.db import models
from core.models import TimeStampedModel


class BotStatus(TimeStampedModel):
    """Track bot operational status."""
    is_active = models.BooleanField(default=False)
    last_activity = models.DateTimeField(null=True, blank=True)
    posts_today = models.IntegerField(default=0)
    errors_today = models.IntegerField(default=0)
    total_posts = models.IntegerField(default=0)
    total_errors = models.IntegerField(default=0)
    uptime_start = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Bot Status'
        verbose_name_plural = 'Bot Status'

    def __str__(self):
        return f"Bot: {'Active' if self.is_active else 'Inactive'}"


class TelegramMessage(TimeStampedModel):
    """Track all Telegram messages sent."""
    message_id = models.BigIntegerField(unique=True, db_index=True)
    channel = models.CharField(max_length=200)
    text = models.TextField()
    media_type = models.CharField(max_length=50, blank=True, choices=[
        ('photo', 'Photo'),
        ('video', 'Video'),
        ('document', 'Document'),
        ('none', 'No Media'),
    ])
    media_file_id = models.CharField(max_length=500, blank=True)
    reply_to_message_id = models.BigIntegerField(null=True, blank=True)
    views = models.IntegerField(default=0)
    forwards = models.IntegerField(default=0)
    replies_count = models.IntegerField(default=0)
    sent_at = models.DateTimeField(auto_now_add=True)
    edit_count = models.IntegerField(default=0)

    class Meta:
        verbose_name = 'Telegram Message'
        verbose_name_plural = 'Telegram Messages'
        ordering = ['-sent_at']
        indexes = [
            models.Index(fields=['channel', '-sent_at']),
        ]

    def __str__(self):
        return f"Msg {self.message_id}: {self.text[:50]}..."


class TelegramCallback(TimeStampedModel):
    """Track callback queries from inline keyboards."""
    callback_id = models.CharField(max_length=200, unique=True)
    user_id = models.BigIntegerField()
    username = models.CharField(max_length=200, blank=True)
    data = models.CharField(max_length=500)
    message_id = models.BigIntegerField(null=True, blank=True)
    answered = models.BooleanField(default=False)
    response = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Telegram Callback'
        verbose_name_plural = 'Telegram Callbacks'

    def __str__(self):
        return f"Callback from {self.username}: {self.data}"
