"""
OpenAI provider implementation.
"""
import time
import logging
from typing import Optional
import httpx

from .base import BaseAIProvider, AIResponse

logger = logging.getLogger(__name__)


class OpenAIProvider(BaseAIProvider):
    """OpenAI API provider."""

    BASE_URL = "https://api.openai.com/v1"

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
            logger.error(f"OpenAI text generation error: {e}")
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
        start_time = time.time()

        payload = {
            "model": "dall-e-3",
            "prompt": prompt,
            "n": 1,
            "size": size,
            "quality": quality,
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.BASE_URL}/images/generations",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json=payload,
                    timeout=120,
                )
                response.raise_for_status()
                data = response.json()

                image_url = data["data"][0]["url"]
                revised_prompt = data["data"][0].get("revised_prompt", prompt)
                duration = int((time.time() - start_time) * 1000)

                ai_response = AIResponse(
                    content=image_url,
                    success=True,
                    model="dall-e-3",
                    duration_ms=duration,
                    metadata={"revised_prompt": revised_prompt},
                )
                self.log_usage('image_generation', ai_response)
                return ai_response

        except Exception as e:
            duration = int((time.time() - start_time) * 1000)
            logger.error(f"OpenAI image generation error: {e}")
            return AIResponse(
                content='',
                success=False,
                duration_ms=duration,
                error=str(e),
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
            "model": "gpt-4-vision-preview",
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
                usage = data.get("usage", {})
                duration = int((time.time() - start_time) * 1000)

                return AIResponse(
                    content=content,
                    success=True,
                    model="gpt-4-vision-preview",
                    input_tokens=usage.get("prompt_tokens", 0),
                    output_tokens=usage.get("completion_tokens", 0),
                    total_tokens=usage.get("total_tokens", 0),
                    duration_ms=duration,
                )

        except Exception as e:
            duration = int((time.time() - start_time) * 1000)
            logger.error(f"OpenAI image analysis error: {e}")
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
