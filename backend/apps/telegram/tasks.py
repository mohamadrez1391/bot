"""
Telegram Celery tasks.
"""
from celery import shared_task
import logging

logger = logging.getLogger(__name__)


@shared_task
def send_telegram_message(text: str, channel_id: str = None, parse_mode: str = 'HTML'):
    """Send a message to Telegram channel."""
    import asyncio
    from .services import TelegramBotService
    service = TelegramBotService()
    return asyncio.run(service.send_message(text, channel_id, parse_mode))


@shared_task
def send_telegram_photo(photo: str, caption: str = '', channel_id: str = None):
    """Send a photo to Telegram channel."""
    import asyncio
    from .services import TelegramBotService
    service = TelegramBotService()
    return asyncio.run(service.send_photo(photo, caption, channel_id))


@shared_task
def reply_to_comment_task(chat_id: int, message_id: int, text: str):
    """Reply to a comment."""
    import asyncio
    from .services import TelegramBotService
    service = TelegramBotService()
    return asyncio.run(service.reply_to_comment(chat_id, message_id, text))


@shared_task
def check_bot_health():
    """Check bot health status."""
    import asyncio
    from .services import TelegramBotService
    from .models import BotStatus
    service = TelegramBotService()
    result = asyncio.run(service.health_check())

    bot_status, _ = BotStatus.objects.get_or_create(id=1)
    bot_status.is_active = result.get('status') == 'healthy'
    from django.utils import timezone
    bot_status.last_activity = timezone.now()
    bot_status.save(update_fields=['is_active', 'last_activity'])

    return result


@shared_task
def update_message_stats():
    """Update views and engagement stats for recent messages."""
    import asyncio
    from .services import TelegramBotService
    from .models import TelegramMessage
    from django.conf import settings

    service = TelegramBotService()
    recent_messages = TelegramMessage.objects.filter(
        media_type='none'
    ).order_by('-sent_at')[:50]

    for msg in recent_messages:
        views = asyncio.run(service.get_message_views(
            settings.TELEGRAM_CHANNEL_ID,
            msg.message_id
        ))
        if views > 0:
            msg.views = views
            msg.save(update_fields=['views'])

    return f"Updated stats for {len(recent_messages)} messages"
