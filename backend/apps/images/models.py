"""
Images models.
"""
from django.db import models
from core.models import TimeStampedModel


class ImageProvider(TimeStampedModel):
    """Image generation provider config."""
    PROVIDER_CHOICES = [
        ('openai', 'OpenAI DALL-E'),
        ('stability', 'Stability AI'),
        ('midjourney', 'Midjourney'),
        ('unsplash', 'Unsplash'),
        ('pexels', 'Pexels'),
    ]

    name = models.CharField(max_length=100)
    provider_type = models.CharField(max_length=50, choices=PROVIDER_CHOICES)
    api_key = models.CharField(max_length=500, blank=True)
    is_active = models.BooleanField(default=False)
    priority = models.IntegerField(default=0)

    class Meta:
        verbose_name = 'Image Provider'
        verbose_name_plural = 'Image Providers'
        ordering = ['-priority', '-is_active']

    def __str__(self):
        return f"{self.name} ({self.provider_type})"


class GeneratedImage(TimeStampedModel):
    """Track generated/found images."""
    post = models.ForeignKey('content.Post', on_delete=models.SET_NULL, null=True, blank=True)
    prompt = models.TextField()
    image_url = models.URLField()
    local_path = models.CharField(max_length=500, blank=True)
    provider = models.CharField(max_length=100)
    model = models.CharField(max_length=200, blank=True)
    width = models.IntegerField(null=True, blank=True)
    height = models.IntegerField(null=True, blank=True)
    is_generated = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Generated Image'
        verbose_name_plural = 'Generated Images'
        ordering = ['-created_at']

    def __str__(self):
        return f"Image: {self.prompt[:50]}"
