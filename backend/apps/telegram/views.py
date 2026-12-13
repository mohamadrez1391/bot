"""
Telegram app views.
"""
import asyncio
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import BotStatus, TelegramMessage
from .serializers import BotStatusSerializer, TelegramMessageSerializer
from .services import TelegramBotService
from .tasks import check_bot_health, send_telegram_message


class BotStatusView(generics.RetrieveAPIView):
    """Get bot status."""
    queryset = BotStatus.objects.all()
    serializer_class = BotStatusSerializer

    def get_object(self):
        obj, _ = BotStatus.objects.get_or_create(id=1)
        return obj


class SendMessageView(APIView):
    """Manually send a message to the channel."""

    def post(self, request):
        text = request.data.get('text')
        if not text:
            return Response({'error': 'text is required'}, status=status.HTTP_400_BAD_REQUEST)

        channel_id = request.data.get('channel_id')
        task = send_telegram_message.delay(text, channel_id)

        return Response({
            'status': 'sending',
            'task_id': task.id,
        })


class MessageListView(generics.ListAPIView):
    """List sent messages."""
    queryset = TelegramMessage.objects.all()
    serializer_class = TelegramMessageSerializer


class BotHealthCheckView(APIView):
    """Check bot health."""

    def get(self, request):
        service = TelegramBotService()
        result = asyncio.run(service.health_check())
        return Response(result)


class BotControlView(APIView):
    """Start/stop the bot."""

    def post(self, request):
        action = request.data.get('action')
        bot_status, _ = BotStatus.objects.get_or_create(id=1)

        if action == 'start':
            bot_status.is_active = True
            from django.utils import timezone
            bot_status.uptime_start = timezone.now()
            bot_status.save()
            return Response({'status': 'started', 'is_active': True})

        elif action == 'stop':
            bot_status.is_active = False
            bot_status.save()
            return Response({'status': 'stopped', 'is_active': False})

        elif action == 'restart':
            bot_status.is_active = False
            bot_status.save()
            # Schedule restart
            from .tasks import check_bot_health
            check_bot_health.delay()
            return Response({'status': 'restarting'})

        return Response({'error': 'Invalid action'}, status=status.HTTP_400_BAD_REQUEST)
