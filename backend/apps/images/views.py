"""
Images app views.
"""
import asyncio
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import ImageProvider, GeneratedImage
from .serializers import ImageProviderSerializer, GeneratedImageSerializer
from .services import ImageService


class ImageProviderListView(generics.ListAPIView):
    """List image providers."""
    queryset = ImageProvider.objects.all()
    serializer_class = ImageProviderSerializer


class ImageProviderDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Image provider CRUD."""
    queryset = ImageProvider.objects.all()
    serializer_class = ImageProviderSerializer


class GenerateImageView(APIView):
    """Generate an image."""

    def post(self, request):
        prompt = request.data.get('prompt')
        if not prompt:
            return Response({'error': 'prompt is required'}, status=status.HTTP_400_BAD_REQUEST)

        size = request.data.get('size', '1024x1024')
        service = ImageService()
        image_url = asyncio.run(service.generate_image(prompt, size))

        if image_url:
            return Response({'image_url': image_url})
        return Response({'error': 'Image generation failed'},
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ImageHistoryView(generics.ListAPIView):
    """List generated images."""
    queryset = GeneratedImage.objects.all()
    serializer_class = GeneratedImageSerializer
