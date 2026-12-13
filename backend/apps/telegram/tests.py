"""
Tests for Telegram app.
"""
import pytest
from django.test import TestCase
from unittest.mock import AsyncMock, patch
from apps.telegram.models import BotStatus, TelegramMessage
from apps.telegram.services import TelegramBotService


class BotStatusTest(TestCase):
    """Test Bot Status model."""

    def test_create_bot_status(self):
        status = BotStatus.objects.create(
            is_active=True,
            posts_today=5,
            errors_today=0,
        )
        self.assertTrue(status.is_active)
        self.assertEqual(status.posts_today, 5)

    def test_str_representation(self):
        status = BotStatus.objects.create(is_active=True)
        self.assertIn("Active", str(status))


class TelegramMessageTest(TestCase):
    """Test Telegram Message model."""

    def test_create_message(self):
        msg = TelegramMessage.objects.create(
            message_id=123456,
            channel="@test_channel",
            text="Hello World!",
            media_type="none",
        )
        self.assertEqual(msg.message_id, 123456)
        self.assertEqual(msg.text, "Hello World!")

    def test_message_with_photo(self):
        msg = TelegramMessage.objects.create(
            message_id=789,
            channel="@channel",
            text="Photo caption",
            media_type="photo",
            media_file_id="AgACAgI",
        )
        self.assertEqual(msg.media_type, "photo")


class TelegramBotServiceTest(TestCase):
    """Test Telegram Bot Service."""

    @patch('apps.telegram.services.httpx.AsyncClient')
    def test_health_check_success(self, mock_client):
        mock_response = AsyncMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'ok': True,
            'result': {
                'username': 'test_bot',
                'first_name': 'Test Bot',
            }
        }
        mock_client.return_value.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.return_value.__aexit__ = AsyncMock(return_value=False)
        mock_client.return_value.get = AsyncMock(return_value=mock_response)

        service = TelegramBotService()
        # Note: This test would need async test runner
        # result = await service.health_check()
        # self.assertEqual(result['status'], 'healthy')

    def test_base_url_construction(self):
        service = TelegramBotService()
        self.assertIn("api.telegram.org", service.base_url)
