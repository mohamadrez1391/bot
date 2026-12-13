"""
AI service layer - orchestrates AI providers.
"""
import logging
from typing import Optional
from django.db import transaction

from .providers.base import AIResponse
from .providers.openai_provider import OpenAIProvider
from .providers.openrouter_provider import OpenRouterProvider
from .providers.gemini_provider import GeminiProvider
from .models import AIProviderConfig

logger = logging.getLogger(__name__)


class AIService:
    """Service for interacting with AI providers."""

    PROVIDER_MAP = {
        'openai': OpenAIProvider,
        'openrouter': OpenRouterProvider,
        'gemini': GeminiProvider,
    }

    def __init__(self, provider_type: Optional[str] = None):
        self._provider_type = provider_type
        self._provider = None

    def _get_provider(self):
        """Get the active AI provider."""
        if self._provider:
            return self._provider

        if self._provider_type:
            config = AIProviderConfig.objects.filter(
                provider_type=self._provider_type,
                is_active=True
            ).first()
        else:
            config = AIProviderConfig.objects.filter(is_active=True).first()

        if not config:
            raise ValueError("No active AI provider configured")

        provider_class = self.PROVIDER_MAP.get(config.provider_type)
        if not provider_class:
            raise ValueError(f"Unknown provider type: {config.provider_type}")

        self._provider = provider_class(config)
        return self._provider

    async def generate_post(
        self,
        topic: str,
        news_context: str = "",
        style: str = "professional",
        language: str = "en",
    ) -> AIResponse:
        """Generate a social media post about a topic."""
        provider = self._get_provider()

        system_prompt = f"""You are an expert tech content writer for a Telegram channel.
Write a {style} post about the given topic.
Language: {language}
Include:
- Engaging title with relevant emoji
- Clear, informative content
- Key highlights or bullet points
- Relevant hashtags
- A call-to-action for engagement

Rules:
- No duplicate content
- Be factual and accurate
- Keep it concise but informative
- Use markdown formatting for Telegram"""

        prompt = f"Topic: {topic}"
        if news_context:
            prompt += f"\n\nNews Context:\n{news_context}"

        response = await provider.generate_text(
            prompt=prompt,
            system_prompt=system_prompt,
            max_tokens=2000,
            temperature=0.8,
        )

        return response

    async def reply_to_comment(
        self,
        comment: str,
        post_context: str = "",
        channel_context: str = "",
    ) -> AIResponse:
        """Generate a reply to a comment."""
        provider = self._get_provider()

        system_prompt = """You are a helpful AI assistant for a tech Telegram channel.
Reply to comments professionally, politely, and concisely.
Rules:
- Be respectful and friendly
- Provide accurate information
- Keep replies short (2-4 sentences max)
- Use appropriate emojis sparingly
- If unsure, acknowledge it honestly
- Never be confrontational"""

        prompt = f"Comment: {comment}"
        if post_context:
            prompt += f"\n\nPost context: {post_context}"
        if channel_context:
            prompt += f"\n\nChannel context: {channel_context}"

        return await provider.generate_text(
            prompt=prompt,
            system_prompt=system_prompt,
            max_tokens=500,
            temperature=0.7,
        )

    async def generate_image_prompt(self, topic: str) -> AIResponse:
        """Generate a detailed image prompt from a topic."""
        provider = self._get_provider()

        system_prompt = """Create a detailed, vivid image generation prompt.
The prompt should be:
- Specific and descriptive
- Suitable for DALL-E or similar generators
- Modern, clean, professional style
- Related to technology/AI/programming
- Appropriate for social media

Output ONLY the image prompt, nothing else."""

        return await provider.generate_text(
            prompt=f"Create an image prompt for a post about: {topic}",
            system_prompt=system_prompt,
            max_tokens=300,
            temperature=0.9,
        )

    async def generate_image(
        self,
        prompt: str,
        size: str = "1024x1024",
    ) -> AIResponse:
        """Generate an image from a prompt."""
        provider = self._get_provider()
        return await provider.generate_image(prompt=prompt, size=size)

    async def analyze_content(self, content: str) -> AIResponse:
        """Analyze content for quality, topics, and sentiment."""
        provider = self._get_provider()

        system_prompt = """Analyze the given content and provide:
1. Main topics (comma-separated)
2. Sentiment (positive/neutral/negative)
3. Quality score (1-10)
4. Suggested improvements
5. Key takeaways

Format as JSON."""

        return await provider.generate_text(
            prompt=f"Analyze this content:\n\n{content}",
            system_prompt=system_prompt,
            max_tokens=1000,
            temperature=0.3,
        )

    async def check_duplicate(self, new_content: str, existing_contents: list[str]) -> AIResponse:
        """Check if content is too similar to existing content."""
        provider = self._get_provider()

        system_prompt = """Compare the new content with existing contents.
Determine if it's sufficiently unique or too similar.
Respond with JSON:
{
    "is_duplicate": true/false,
    "similarity_score": 0-100,
    "reason": "explanation"
}"""

        existing_text = "\n---\n".join(existing_contents[:10])
        prompt = f"New content:\n{new_content}\n\nExisting contents:\n{existing_text}"

        return await provider.generate_text(
            prompt=prompt,
            system_prompt=system_prompt,
            max_tokens=500,
            temperature=0.2,
        )

    async def health_check(self) -> dict:
        """Check health of all configured providers."""
        results = {}
        for provider_type, provider_class in self.PROVIDER_MAP.items():
            try:
                config = AIProviderConfig.objects.filter(
                    provider_type=provider_type,
                    is_active=True
                ).first()
                if config:
                    provider = provider_class(config)
                    is_healthy = await provider.health_check()
                    results[provider_type] = {
                        'status': 'healthy' if is_healthy else 'unhealthy',
                        'model': config.model_name,
                    }
                else:
                    results[provider_type] = {'status': 'not_configured'}
            except Exception as e:
                results[provider_type] = {'status': 'error', 'error': str(e)}
        return results
