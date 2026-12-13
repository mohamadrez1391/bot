"""
Comments Celery tasks.
"""
from celery import shared_task
import logging

logger = logging.getLogger(__name__)


@shared_task
def reply_to_pending_comments():
    """Reply to all pending comments."""
    import asyncio
    from .services import CommentService
    service = CommentService()
    count = asyncio.run(service.reply_to_pending_comments())
    return f"Replied to {count} comments"


@shared_task
def analyze_new_comments():
    """Analyze sentiment and intent for new comments."""
    import asyncio
    from .models import Comment
    from .services import CommentService

    service = CommentService()
    unanalyzed = Comment.objects.filter(sentiment='', intent='')

    for comment in unanalyzed:
        asyncio.run(service.analyze_comment(comment))

    return f"Analyzed {len(unanalyzed)} comments"
