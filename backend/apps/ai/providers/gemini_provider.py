"""
Google Gemini provider implementation.
"""
import time
import logging
from typing import Optional
import httpx

from .base import BaseAIProvider, AIResponse

logger = logging.getLogger(__name__)


class GeminiProvider(BaseAIProvider):
    """Google Gemini API provider."""

    BASE_URL = "https://generativelanguage.googleapis.com/v1beta"

    async def generate_text(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
    ) -> AIResponse:
        start_time = time.time()

        contents = []
        if system_prompt:
            contents.append({
                "role": "user",
                "parts": [{"text": system_prompt}]
            })
            contents.append({
                "role": "model",
                "parts": [{"text": "Understood. I'll follow these instructions."}]
            })

        contents.append({
            "role": "user",
            "parts": [{"text": prompt}]
        })

        payload = {
            "contents": contents,
            "generationConfig": {
                "maxOutputTokens": max_tokens or self.max_tokens,
                "temperature": temperature or self.temperature,
            },
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.BASE_URL}/models/{self.model}:generateContent?key={self.api_key}",
                    headers={"Content-Type": "application/json"},
                    json=payload,
                    timeout=60,
                )
                response.raise_for_status()
                data = response.json()

                content = data["candidates"][0]["content"]["parts"][0]["text"]
                usage = data.get("usageMetadata", {})
                duration = int((time.time() - start_time) * 1000)

                ai_response = AIResponse(
                    content=content,
                    success=True,
                    model=self.model,
                    input_tokens=usage.get("promptTokenCount", 0),
                    output_tokens=usage.get("candidatesTokenCount", 0),
                    total_tokens=usage.get("totalTokenCount", 0),
                    duration_ms=duration,
                )
                self.log_usage('text_generation', ai_response)
                return ai_response

        except Exception as e:
            duration = int((time.time() - start_time) * 1000)
            logger.error(f"Gemini text generation error: {e}")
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
        """Gemini's Imagen model for image generation."""
        start_time = time.time()

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.BASE_URL}/models/imagen-3.0-generate-002:predict?key={self.api_key}",
                    headers={"Content-Type": "application/json"},
                    json={
                        "instances": [{"prompt": prompt}],
                        "parameters": {"sampleCount": 1},
                    },
                    timeout=120,
                )
                response.raise_for_status()
                data = response.json()

                # Extract base64 image
                image_data = data["predictions"][0]["bytesBase64Encoded"]
                duration = int((time.time() - start_time) * 1000)

                ai_response = AIResponse(
                    content=image_data,
                    success=True,
                    model="imagen-3.0",
                    duration_ms=duration,
                    metadata={"format": "base64"},
                )
                self.log_usage('image_generation', ai_response)
                return ai_response

        except Exception as e:
            duration = int((time.time() - start_time) * 1000)
            logger.error(f"Gemini image generation error: {e}")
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

        # Download image first
        try:
            async with httpx.AsyncClient() as client:
                img_response = await client.get(image_url, timeout=30)
                img_response.raise_for_status()
                import base64
                image_data = base64.b64encode(img_response.content).decode()

            # Determine mime type
            content_type = img_response.headers.get('content-type', 'image/jpeg')
            mime_type = content_type.split(';')[0] if ';' in content_type else content_type

            payload = {
                "contents": [{
                    "parts": [
                        {"text": prompt},
                        {
                            "inlineData": {
                                "mimeType": mime_type,
                                "data": image_data,
                            }
                        }
                    ]
                }]
            }

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.BASE_URL}/models/{self.model}:generateContent?key={self.api_key}",
                    headers={"Content-Type": "application/json"},
                    json=payload,
                    timeout=60,
                )
                response.raise_for_status()
                data = response.json()

                content = data["candidates"][0]["content"]["parts"][0]["text"]
                duration = int((time.time() - start_time) * 1000)

                return AIResponse(
                    content=content,
                    success=True,
                    model=self.model,
                    duration_ms=duration,
                )

        except Exception as e:
            duration = int((time.time() - start_time) * 1000)
            logger.error(f"Gemini image analysis error: {e}")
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
                    f"{self.BASE_URL}/models?key={self.api_key}",
                    timeout=10,
                )
                return response.status_code == 200
        except Exception:
            return False
