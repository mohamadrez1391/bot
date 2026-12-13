"""
Telegram bot service layer.
"""
import logging
from typing import Optional, List
import httpx

from django.conf import settings
from django.utils import timezone

from .models import BotStatus, TelegramMessage

logger = logging.getLogger(__name__)


class TelegramBotService:
    """Service for interacting with Telegram Bot API."""

    BASE_URL = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}"

    def __init__(self):
        self.token = settings.TELEGRAM_BOT_TOKEN
        self.channel_id = settings.TELEGRAM_CHANNEL_ID
        self.base_url = f"https://api.telegram.org/bot{self.token}"

    async def send_message(
        self,
        text: str,
        channel_id: Optional[str] = None,
        parse_mode: str = 'HTML',
        reply_to_message_id: Optional[int] = None,
        disable_preview: bool = False,
    ) -> Optional[int]:
        """Send a message to a channel. Returns message_id."""
        channel = channel_id or self.channel_id

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.base_url}/sendMessage",
                    json={
                        'chat_id': channel,
                        'text': text,
                        'parse_mode': parse_mode,
                        'disable_web_page_preview': disable_preview,
                        'reply_to_message_id': reply_to_message_id,
                    },
                    timeout=30,
                )
                response.raise_for_status()
                data = response.json()

                if data.get('ok'):
                    message_id = data['result']['message_id']
                    # Save to database
                    TelegramMessage.objects.create(
                        message_id=message_id,
                        channel=channel,
                        text=text,
                        media_type='none',
                        reply_to_message_id=reply_to_message_id,
                    )
                    logger.info(f"Message sent to {channel}: ID {message_id}")
                    return message_id
                else:
                    logger.error(f"Telegram API error: {data}")
                    return None

            except Exception as e:
                logger.error(f"Error sending message: {e}")
                self._log_error()
                return None

    async def send_photo(
        self,
        photo: str,
        caption: str = '',
        channel_id: Optional[str] = None,
        parse_mode: str = 'HTML',
    ) -> Optional[int]:
        """Send a photo with caption. Returns message_id."""
        channel = channel_id or self.channel_id

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.base_url}/sendPhoto",
                    json={
                        'chat_id': channel,
                        'photo': photo,
                        'caption': caption,
                        'parse_mode': parse_mode,
                    },
                    timeout=60,
                )
                response.raise_for_status()
                data = response.json()

                if data.get('ok'):
                    message_id = data['result']['message_id']
                    TelegramMessage.objects.create(
                        message_id=message_id,
                        channel=channel,
                        text=caption,
                        media_type='photo',
                        media_file_id=photo,
                    )
                    logger.info(f"Photo sent to {channel}: ID {message_id}")
                    return message_id
                else:
                    logger.error(f"Telegram API error: {data}")
                    return None

            except Exception as e:
                logger.error(f"Error sending photo: {e}")
                self._log_error()
                return None

    async def reply_to_comment(
        self,
        chat_id: int,
        message_id: int,
        text: str,
        parse_mode: str = 'HTML',
    ) -> Optional[int]:
        """Reply to a specific message (comment)."""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.base_url}/sendMessage",
                    json={
                        'chat_id': chat_id,
                        'text': text,
                        'parse_mode': parse_mode,
                        'reply_to_message_id': message_id,
                    },
                    timeout=30,
                )
                response.raise_for_status()
                data = response.json()

                if data.get('ok'):
                    reply_id = data['result']['message_id']
                    logger.info(f"Reply sent to message {message_id}: ID {reply_id}")
                    return reply_id
                return None

            except Exception as e:
                logger.error(f"Error replying to comment: {e}")
                return None

    async def get_message_comments(
        self,
        channel_id: str,
        message_id: int,
    ) -> List[dict]:
        """Get comments/replies for a message."""
        async with httpx.AsyncClient() as client:
            try:
                # Get updates for the channel
                response = await client.get(
                    f"{self.base_url}/getUpdates",
                    params={
                        'allowed_updates': '["message"]',
                        'limit': 100,
                    },
                    timeout=30,
                )
                response.raise_for_status()
                data = response.json()

                comments = []
                if data.get('ok'):
                    for update in data['result']:
                        msg = update.get('message', {})
                        if (msg.get('reply_to_message', {}).get('message_id') == message_id and
                                msg.get('chat', {}).get('id') == channel_id):
                            comments.append({
                                'message_id': msg['message_id'],
                                'user_id': msg['from']['id'],
                                'username': msg['from'].get('username', ''),
                                'text': msg.get('text', ''),
                                'date': msg.get('date'),
                            })
                return comments

            except Exception as e:
                logger.error(f"Error getting comments: {e}")
                return []

    async def get_chat_member_count(self, channel_id: Optional[str] = None) -> int:
        """Get the number of members in a channel."""
        channel = channel_id or self.channel_id
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.base_url}/getChatMemberCount",
                    params={'chat_id': channel},
                    timeout=10,
                )
                response.raise_for_status()
                data = response.json()
                return data.get('result', 0) if data.get('ok') else 0
            except Exception as e:
                logger.error(f"Error getting member count: {e}")
                return 0

    async def get_message_views(
        self,
        channel_id: str,
        message_id: int,
    ) -> int:
        """Get views for a specific message."""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.base_url}/getMessageViewCount",
                    params={
                        'chat_id': channel_id,
                        'message_id': message_id,
                    },
                    timeout=10,
                )
                response.raise_for_status()
                data = response.json()
                return data.get('result', 0) if data.get('ok') else 0
            except Exception as e:
                logger.error(f"Error getting message views: {e}")
                return 0

    async def delete_message(
        self,
        channel_id: str,
        message_id: int,
    ) -> bool:
        """Delete a message."""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.base_url}/deleteMessage",
                    json={
                        'chat_id': channel_id,
                        'message_id': message_id,
                    },
                    timeout=10,
                )
                response.raise_for_status()
                data = response.json()
                return data.get('ok', False)
            except Exception as e:
                logger.error(f"Error deleting message: {e}")
                return False

    async def edit_message(
        self,
        channel_id: str,
        message_id: int,
        text: str,
        parse_mode: str = 'HTML',
    ) -> bool:
        """Edit a sent message."""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.base_url}/editMessageText",
                    json={
                        'chat_id': channel_id,
                        'message_id': message_id,
                        'text': text,
                        'parse_mode': parse_mode,
                    },
                    timeout=30,
                )
                response.raise_for_status()
                data = response.json()
                if data.get('ok'):
                    TelegramMessage.objects.filter(
                        message_id=message_id
                    ).update(edit_count=models.F('edit_count') + 1)
                return data.get('ok', False)
            except Exception as e:
                logger.error(f"Error editing message: {e}")
                return False

    async def health_check(self) -> dict:
        """Check bot connectivity."""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.base_url}/getMe",
                    timeout=10,
                )
                response.raise_for_status()
                data = response.json()
                if data.get('ok'):
                    bot_info = data['result']
                    return {
                        'status': 'healthy',
                        'bot_username': bot_info.get('username'),
                        'bot_name': bot_info.get('first_name'),
                    }
                return {'status': 'unhealthy', 'error': 'API returned not ok'}
            except Exception as e:
                return {'status': 'unhealthy', 'error': str(e)}

    def _log_error(self):
        """Increment error count in bot status."""
        try:
            bot_status, _ = BotStatus.objects.get_or_create(id=1)
            bot_status.errors_today += 1
            bot_status.total_errors += 1
            bot_status.save(update_fields=['errors_today', 'total_errors'])
        except Exception:
            pass
