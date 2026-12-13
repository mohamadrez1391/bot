"""
OpenRouter provider implementation.
"""
import time
import logging
from typing import Optional
import httpx

from .base import BaseAIProvider, AIResponse

logger = logging.getLogger(__name__)


class OpenRouterProvider(BaseAIProvider):
    """OpenRouter API provider - supports multiple models."""

    BASE_URL = "https://openrouter.ai/api/v1"

    async def generate_text(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
    ) -> AIResponse:
        start_time = time.time()

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens or self.max_tokens,
            "temperature": temperature or self.temperature,
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.BASE_URL}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                        "HTTP-Referer": "https://telegram-bot.local",
                        "X-Title": "Telegram Bot Manager",
                    },
                    json=payload,
                    timeout=60,
                )
                response.raise_for_status()
                data = response.json()

                content = data["choices"][0]["message"]["content"]
                usage = data.get("usage", {})
                duration = int((time.time() - start_time) * 1000)

                ai_response = AIResponse(
                    content=content,
                    success=True,
                    model=data.get("model", self.model),
                    input_tokens=usage.get("prompt_tokens", 0),
                    output_tokens=usage.get("completion_tokens", 0),
                    total_tokens=usage.get("total_tokens", 0),
                    duration_ms=duration,
                )
                self.log_usage('text_generation', ai_response)
                return ai_response

        except Exception as e:
            duration = int((time.time() - start_time) * 1000)
            logger.error(f"OpenRouter text generation error: {e}")
            return AIResponse(
                content='',
                success=False,
                duration_ms=duration,
                error=str(e),
            )

    async def generate_image(
        self,
        prompt: str,
        size: str = "1024x1024",
        quality: str = "standard",
    ) -> AIResponse:
        """OpenRouter doesn't natively support image generation.
        Falls back to using DALL-E via OpenRouter if available."""
        # OpenRouter primarily handles text models
        # For image generation, we'd use a different approach or fallback
        return AIResponse(
            content='',
            success=False,
            error="OpenRouter does not support direct image generation. Use OpenAI or dedicated image provider.",
        )

    async def analyze_image(
        self,
        image_url: str,
        prompt: str = "Describe this image in detail.",
    ) -> AIResponse:
        start_time = time.time()

        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": image_url}},
                ],
            }
        ]

        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": 1000,
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.BASE_URL}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json=payload,
                    timeout=60,
                )
                response.raise_for_status()
                data = response.json()

                content = data["choices"][0]["message"]["content"]
                duration = int((time.time() - start_time) * 1000)

                return AIResponse(
                    content=content,
                    success=True,
                    model=self.model,
                    duration_ms=duration,
                )

        except Exception as e:
            duration = int((time.time() - start_time) * 1000)
            logger.error(f"OpenRouter image analysis error: {e}")
            return AIResponse(
                content='',
                success=False,
                duration_ms=duration,
                error=str(e),
            )

    async def health_check(self) -> bool:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.BASE_URL}/models",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    timeout=10,
                )
                return response.status_code == 200
        except Exception:
            return False
