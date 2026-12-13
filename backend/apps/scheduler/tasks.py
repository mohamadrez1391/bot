"""
Scheduler Celery tasks.
"""
from celery import shared_task
import logging
from django.utils import timezone

logger = logging.getLogger(__name__)


@shared_task
def check_paused_status():
    """Check if scheduler is paused."""
    from .models import ScheduleOverride
    override = ScheduleOverride.objects.first()
    if override and override.is_paused:
        if override.resume_at and override.resume_at <= timezone.now():
            override.is_paused = False
            override.save(update_fields=['is_paused'])
            return "Scheduler resumed automatically"
        return "Scheduler is paused"
    return "Scheduler is active"


@shared_task
def get_schedule_status():
    """Get current schedule status."""
    from .models import Schedule, ScheduleConfig, ScheduleOverride
    from apps.content.models import Post

    config, _ = ScheduleConfig.objects.get_or_create(id=1)
    override = ScheduleOverride.objects.first()

    pending = Schedule.objects.filter(status='pending').count()
    next_post = Schedule.objects.filter(
        status='pending',
        scheduled_at__gt=timezone.now()
    ).order_by('scheduled_at').first()

    return {
        'is_paused': override.is_paused if override else False,
        'daily_post_count': config.daily_post_count,
        'pending_schedules': pending,
        'next_post_at': next_post.scheduled_at.isoformat() if next_post else None,
    }
