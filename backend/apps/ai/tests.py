"""
Tests for AI app.
"""
import pytest
from django.test import TestCase
from unittest.mock import AsyncMock, patch, MagicMock
from apps.ai.providers.base import AIResponse
from apps.ai.services import AIService
from apps.ai.models import AIProviderConfig


class AIResponseTest(TestCase):
    """Test AI Response dataclass."""

    def test_success_response(self):
        response = AIResponse(
            content="Test content",
            success=True,
            model="gpt-4",
            input_tokens=100,
            output_tokens=50,
            total_tokens=150,
        )
        self.assertTrue(response.success)
        self.assertEqual(response.content, "Test content")
        self.assertEqual(response.total_tokens, 150)

    def test_error_response(self):
        response = AIResponse(
            content='',
            success=False,
            error="API Error",
        )
        self.assertFalse(response.success)
        self.assertEqual(response.error, "API Error")


class AIServiceTest(TestCase):
    """Test AI Service."""

    def setUp(self):
        self.config = AIProviderConfig.objects.create(
            name="Test OpenAI",
            provider_type="openai",
            api_key="test-key-123",
            model_name="gpt-4",
            is_active=True,
            priority=1,
        )

    def test_get_provider(self):
        service = AIService(provider_type="openai")
        provider = service._get_provider()
        self.assertIsNotNone(provider)
        self.assertEqual(provider.config.provider_type, "openai")


class AIProviderConfigTest(TestCase):
    """Test AI Provider Config model."""

    def test_create_config(self):
        config = AIProviderConfig.objects.create(
            name="Test Provider",
            provider_type="openrouter",
            api_key="test-key",
            model_name="gpt-4",
        )
        self.assertEqual(config.name, "Test Provider")
        self.assertEqual(config.provider_type, "openrouter")

    def test_str_representation(self):
        config = AIProviderConfig.objects.create(
            name="OpenAI",
            provider_type="openai",
            api_key="key",
            is_active=True,
        )
        self.assertIn("OpenAI", str(config))
        self.assertIn("Active", str(config))
