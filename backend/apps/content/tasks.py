"""
Content Celery tasks.
"""
from celery import shared_task
import logging
from django.utils import timezone

logger = logging.getLogger(__name__)


@shared_task(name='apps.content.tasks.generate_daily_content')
def generate_daily_content():
    """Generate all posts for the day."""
    import asyncio
    from .services import ContentService
    from apps.scheduler.models import ScheduleConfig

    config = ScheduleConfig.objects.get_or_create(id=1)[0]
    service = ContentService()

    posts_needed = config.daily_post_count
    posts_created = 0

    for _ in range(posts_needed):
        try:
            post = asyncio.run(service.generate_post_from_news())
            if post:
                posts_created += 1
                logger.info(f"Generated post {posts_created}/{posts_needed}: {post.title[:50]}")
        except Exception as e:
            logger.error(f"Error generating post: {e}")

    return f"Generated {posts_created}/{posts_needed} posts"


@shared_task(name='apps.content.tasks.check_and_publish')
def check_and_publish():
    """Check for scheduled posts and publish them."""
    import asyncio
    from .services import ContentService
    from apps.scheduler.models import Schedule

    service = ContentService()
    now = timezone.now()

    # Get pending schedules that are due
    due_schedules = Schedule.objects.filter(
        status='pending',
        scheduled_at__lte=now,
        post__status='scheduled',
    ).select_related('post')

    published_count = 0
    for schedule in due_schedules:
        try:
            success = asyncio.run(service.publish_post(schedule.post))
            if success:
                schedule.status = 'completed'
                schedule.completed_at = now
                schedule.save(update_fields=['status', 'completed_at'])
                published_count += 1
            else:
                schedule.status = 'failed'
                schedule.error_message = 'Publishing failed'
                schedule.save(update_fields=['status', 'error_message'])
        except Exception as e:
            logger.error(f"Error publishing scheduled post {schedule.id}: {e}")
            schedule.status = 'failed'
            schedule.error_message = str(e)
            schedule.save(update_fields=['status', 'error_message'])

    return f"Published {published_count} scheduled posts"


@shared_task
def regenerate_post_image(post_id: int):
    """Regenerate image for a post."""
    import asyncio
    from .services import ContentService
    from apps.images.services import ImageService
    from .models import Post

    try:
        post = Post.objects.get(id=post_id)
        image_service = ImageService()
        image_url = asyncio.run(image_service.generate_or_find(
            post.image_prompt or post.title,
            post.image_url,
        ))
        if image_url:
            post.image_url = image_url
            post.save(update_fields=['image_url'])
            return f"Regenerated image for post {post_id}"
        return f"Failed to regenerate image for post {post_id}"
    except Post.DoesNotExist:
        return f"Post {post_id} not found"
