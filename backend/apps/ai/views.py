"""
AI app views.
"""
import asyncio
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import AIProviderConfig, AIUsageLog, AIUsageStats
from .serializers import (
    AIProviderConfigSerializer, AIProviderConfigListSerializer,
    AIUsageLogSerializer, AIUsageStatsSerializer,
    AIGeneratePostSerializer, AIReplyCommentSerializer,
)
from .services import AIService


class AIProviderListView(generics.ListAPIView):
    """List all AI providers."""
    queryset = AIProviderConfig.objects.all()
    serializer_class = AIProviderConfigListSerializer


class AIProviderDetailView(generics.RetrieveUpdateDestroyAPIView):
    """AI provider CRUD."""
    queryset = AIProviderConfig.objects.all()
    serializer_class = AIProviderConfigSerializer


class AIGeneratePostView(APIView):
    """Generate a post using AI."""

    def post(self, request):
        serializer = AIGeneratePostSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        service = AIService()
        response = asyncio.run(service.generate_post(
            topic=serializer.validated_data['topic'],
            news_context=serializer.validated_data.get('news_context', ''),
            style=serializer.validated_data.get('style', 'professional'),
            language=serializer.validated_data.get('language', 'en'),
        ))

        if response.success:
            return Response({
                'content': response.content,
                'model': response.model,
                'tokens_used': response.total_tokens,
                'duration_ms': response.duration_ms,
            })
        return Response({'error': response.error}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class AIGenerateImageView(APIView):
    """Generate an image using AI."""

    def post(self, request):
        prompt = request.data.get('prompt')
        size = request.data.get('size', '1024x1024')

        if not prompt:
            return Response({'error': 'prompt is required'}, status=status.HTTP_400_BAD_REQUEST)

        service = AIService()
        response = asyncio.run(service.generate_image(prompt=prompt, size=size))

        if response.success:
            return Response({
                'image_url': response.content,
                'model': response.model,
                'duration_ms': response.duration_ms,
                'metadata': response.metadata,
            })
        return Response({'error': response.error}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class AIGenerateImagePromptView(APIView):
    """Generate an image prompt from a topic."""

    def post(self, request):
        topic = request.data.get('topic')
        if not topic:
            return Response({'error': 'topic is required'}, status=status.HTTP_400_BAD_REQUEST)

        service = AIService()
        response = asyncio.run(service.generate_image_prompt(topic))

        if response.success:
            return Response({'prompt': response.content})
        return Response({'error': response.error}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class AIReplyCommentView(APIView):
    """Generate AI reply to a comment."""

    def post(self, request):
        serializer = AIReplyCommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        service = AIService()
        response = asyncio.run(service.reply_to_comment(
            comment=serializer.validated_data['comment'],
            post_context=serializer.validated_data.get('post_context', ''),
            channel_context=serializer.validated_data.get('channel_context', ''),
        ))

        if response.success:
            return Response({
                'reply': response.content,
                'model': response.model,
                'tokens_used': response.total_tokens,
            })
        return Response({'error': response.error}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class AIAnalyzeContentView(APIView):
    """Analyze content using AI."""

    def post(self, request):
        content = request.data.get('content')
        if not content:
            return Response({'error': 'content is required'}, status=status.HTTP_400_BAD_REQUEST)

        service = AIService()
        response = asyncio.run(service.analyze_content(content))

        if response.success:
            return Response({'analysis': response.content})
        return Response({'error': response.error}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class AIHealthCheckView(APIView):
    """Check health of AI providers."""

    def get(self, request):
        service = AIService()
        results = asyncio.run(service.health_check())
        return Response(results)


class AIUsageLogListView(generics.ListAPIView):
    """List AI usage logs."""
    queryset = AIUsageLog.objects.select_related('provider').all()
    serializer_class = AIUsageLogSerializer


class AIUsageStatsView(generics.ListAPIView):
    """AI usage statistics."""
    queryset = AIUsageStats.objects.all()
    serializer_class = AIUsageStatsSerializer
