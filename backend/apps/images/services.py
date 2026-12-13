"""
Images service layer.
"""
import logging
from typing import Optional
import httpx

from apps.ai.services import AIService
from apps.ai.models import AIProviderConfig

from .models import ImageProvider, GeneratedImage

logger = logging.getLogger(__name__)


class ImageService:
    """Service for image generation and discovery."""

    def __init__(self):
        self.ai_service = AIService()

    async def generate_image(self, prompt: str, size: str = "1024x1024") -> Optional[str]:
        """Generate an image using AI."""
        response = await self.ai_service.generate_image(prompt, size)
        if response.success:
            # Save to database
            GeneratedImage.objects.create(
                prompt=prompt,
                image_url=response.content,
                provider=response.model,
                is_generated=True,
            )
            return response.content
        return None

    async def find_stock_image(self, query: str) -> Optional[str]:
        """Find a stock image from Unsplash/Pexels."""
        # Try Unsplash
        unsplash_url = await self._search_unsplash(query)
        if unsplash_url:
            return unsplash_url

        # Try Pexels
        pexels_url = await self._search_pexels(query)
        if pexels_url:
            return pexels_url

        return None

    async def _search_unsplash(self, query: str) -> Optional[str]:
        """Search Unsplash for an image."""
        try:
            # Note: In production, use Unsplash API with proper key
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://api.unsplash.com/search/photos",
                    params={
                        'query': query,
                        'per_page': 1,
                        'client_id': 'YOUR_UNSPLASH_KEY',  # Configure this
                    },
                    timeout=10,
                )
                if response.status_code == 200:
                    data = response.json()
                    if data.get('results'):
                        return data['results'][0]['urls']['regular']
        except Exception as e:
            logger.error(f"Unsplash search error: {e}")
        return None

    async def _search_pexels(self, query: str) -> Optional[str]:
        """Search Pexels for an image."""
        try:
            # Note: In production, use Pexels API with proper key
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    "https://api.pexels.com/v1/search",
                    params={'query': query, 'per_page': 1},
                    headers={'Authorization': 'YOUR_PEXELS_KEY'},  # Configure this
                    timeout=10,
                )
                if response.status_code == 200:
                    data = response.json()
                    if data.get('photos'):
                        return data['photos'][0]['src']['large']
        except Exception as e:
            logger.error(f"Pexels search error: {e}")
        return None

    async def generate_or_find(
        self,
        prompt: str,
        fallback_url: Optional[str] = None,
    ) -> Optional[str]:
        """Try to generate image, fallback to stock, then to provided URL."""
        # 1. Try AI generation
        generated = await self.generate_image(prompt)
        if generated:
            return generated

        # 2. Try stock images
        stock = await self.find_stock_image(prompt)
        if stock:
            return stock

        # 3. Fallback to provided URL
        return fallback_url

    def get_image_history(self, limit: int = 50):
        """Get recently generated images."""
        return list(GeneratedImage.objects.all()[:limit])
