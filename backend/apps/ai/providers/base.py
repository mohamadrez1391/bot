"""
Base AI provider - Abstract interface for all providers.
"""
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class AIResponse:
    """Standard AI response format."""
    content: str
    success: bool
    model: str = ''
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    duration_ms: int = 0
    error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class BaseAIProvider(ABC):
    """Abstract base class for AI providers."""

    def __init__(self, config):
        self.config = config
        self.api_key = config.api_key
        self.model = config.model_name
        self.max_tokens = config.max_tokens
        self.temperature = config.temperature

    @abstractmethod
    async def generate_text(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
    ) -> AIResponse:
        """Generate text from a prompt."""
        pass

    @abstractmethod
    async def generate_image(
        self,
        prompt: str,
        size: str = "1024x1024",
        quality: str = "standard",
    ) -> AIResponse:
        """Generate an image from a prompt."""
        pass

    @abstractmethod
    async def analyze_image(
        self,
        image_url: str,
        prompt: str = "Describe this image in detail.",
    ) -> AIResponse:
        """Analyze/describe an image."""
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """Check if the provider is working."""
        pass

    def _format_system_prompt(self, task: str) -> str:
        """Get system prompt for different tasks."""
        system_prompts = {
            'post_generation': """You are an expert tech content writer for a Telegram channel.
Create engaging, informative posts about technology, AI, and programming.
Write in a professional yet accessible tone.
Include relevant emojis sparingly.
Structure posts with clear headers and sections.
Always provide accurate, up-to-date information.""",

            'comment_reply': """You are a helpful AI assistant for a tech Telegram channel.
Reply to comments professionally, politely, and concisely.
Base your replies on facts and technical knowledge.
Keep responses short but informative.
Use a friendly, helpful tone.
If you don't know something, say so honestly.""",

            'image_prompt': """Create a detailed, vivid prompt for generating a tech-related image.
The prompt should be specific, descriptive, and suitable for DALL-E or similar image generators.
Focus on modern, clean, professional visuals.""",

            'news_analysis': """You are a news analyst specializing in technology.
Analyze the given news and provide:
1. Key points
2. Impact assessment
3. Technical significance
4. Brief summary for social media""",
        }
        return system_prompts.get(task, system_prompts['post_generation'])

    def log_usage(self, task_type: str, response: AIResponse):
        """Log API usage for tracking."""
        try:
            from apps.ai.models import AIUsageLog
            AIUsageLog.objects.create(
                provider=self.config,
                task_type=task_type,
                input_tokens=response.input_tokens,
                output_tokens=response.output_tokens,
                total_tokens=response.total_tokens,
                duration_ms=response.duration_ms,
                success=response.success,
                error_message=response.error or '',
            )
        except Exception as e:
            logger.error(f"Failed to log AI usage: {e}")
