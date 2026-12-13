"""
AI models - Provider configuration and usage tracking.
"""
from django.db import models
from core.models import TimeStampedModel


class AIProvider(TimeStampedModel):
    """AI Provider types."""
    OPENAI = 'openai'
    OPENROUTER = 'openrouter'
    GEMINI = 'gemini'

    CHOICES = [
        (OPENAI, 'OpenAI'),
        (OPENROUTER, 'OpenRouter'),
        (GEMINI, 'Gemini'),
    ]


class AIProviderConfig(TimeStampedModel):
    """AI provider configuration."""
    name = models.CharField(max_length=100)
    provider_type = models.CharField(max_length=50, choices=AIProvider.CHOICES)
    api_key = models.CharField(max_length=500)
    model_name = models.CharField(max_length=200, default='gpt-4')
    is_active = models.BooleanField(default=False)
    priority = models.IntegerField(default=0, help_text='Higher priority = used first')
    max_tokens = models.IntegerField(default=4096)
    temperature = models.FloatField(default=0.7)
    rate_limit = models.IntegerField(default=60, help_text='Requests per minute')
    cost_per_1k_tokens = models.DecimalField(max_digits=10, decimal_places=6, default=0.0)

    class Meta:
        verbose_name = 'AI Provider Config'
        verbose_name_plural = 'AI Provider Configs'
        ordering = ['-priority', '-is_active']

    def __str__(self):
        return f"{self.name} ({self.provider_type}) - {'Active' if self.is_active else 'Inactive'}"


class AIUsageLog(TimeStampedModel):
    """Track AI API usage."""
    provider = models.ForeignKey(AIProviderConfig, on_delete=models.CASCADE, related_name='usage_logs')
    task_type = models.CharField(max_length=50, choices=[
        ('text_generation', 'Text Generation'),
        ('image_generation', 'Image Generation'),
        ('comment_reply', 'Comment Reply'),
        ('content_rewrite', 'Content Rewrite'),
        ('summarization', 'Summarization'),
    ])
    input_tokens = models.IntegerField(default=0)
    output_tokens = models.IntegerField(default=0)
    total_tokens = models.IntegerField(default=0)
    cost = models.DecimalField(max_digits=10, decimal_places=6, default=0)
    duration_ms = models.IntegerField(default=0)
    success = models.BooleanField(default=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'AI Usage Log'
        verbose_name_plural = 'AI Usage Logs'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['provider', '-created_at']),
            models.Index(fields=['task_type', '-created_at']),
        ]

    def __str__(self):
        return f"{self.task_type} via {self.provider.name} - {'OK' if self.success else 'FAIL'}"


class AIUsageStats(TimeStampedModel):
    """Daily aggregated AI usage stats."""
    date = models.DateField(unique=True)
    total_requests = models.IntegerField(default=0)
    total_input_tokens = models.IntegerField(default=0)
    total_output_tokens = models.IntegerField(default=0)
    total_cost = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    text_gen_count = models.IntegerField(default=0)
    image_gen_count = models.IntegerField(default=0)
    comment_reply_count = models.IntegerField(default=0)
    error_count = models.IntegerField(default=0)

    class Meta:
        verbose_name = 'AI Usage Stats'
        verbose_name_plural = 'AI Usage Stats'
        ordering = ['-date']

    def __str__(self):
        return f"Stats for {self.date}"
