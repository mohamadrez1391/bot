"""
Core views - Dashboard, health check, bot status.
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from django.db import models
from django.db.models import Count, Q

from apps.news.models import NewsArticle
from apps.content.models import Post
from apps.comments.models import Comment
from apps.analytics.models import PostAnalytics
from apps.scheduler.models import Schedule
from apps.ai.models import AIProviderConfig
from apps.telegram.models import BotStatus


class DashboardView(APIView):
    """Main dashboard endpoint with all stats."""

    def get(self, request):
        now = timezone.now()
        today = now.date()

        # Post stats
        total_posts = Post.objects.count()
        published_posts = Post.objects.filter(status='published').count()
        scheduled_posts = Post.objects.filter(status='scheduled').count()
        today_posts = Post.objects.filter(published_at__date=today).count()

        # Comment stats
        total_comments = Comment.objects.count()
        pending_comments = Comment.objects.filter(is_replied=False).count()

        # Analytics
        total_views = PostAnalytics.objects.aggregate(
            total=models.Sum('views')
        )['total'] or 0
        total_reactions = PostAnalytics.objects.aggregate(
            total=models.Sum('reactions')
        )['total'] or 0

        # Next scheduled post
        next_post = Schedule.objects.filter(
            status='pending',
            scheduled_at__gt=now
        ).order_by('scheduled_at').first()

        # Bot status
        bot_status = BotStatus.objects.first()
        bot_is_active = bot_status.is_active if bot_status else False

        # AI status
        active_ai = AIProviderConfig.objects.filter(is_active=True).first()
        ai_status = 'active' if active_ai else 'inactive'

        # News count
        fresh_news = NewsArticle.objects.filter(
            fetched_at__date=today
        ).count()

        # Error count (last 24h)
        from django.contrib.admin.models import LogEntry
        error_count = LogEntry.objects.filter(
            action_time__gte=now - timezone.timedelta(hours=24),
            change_message__icontains='error'
        ).count()

        return Response({
            'bot_status': 'active' if bot_is_active else 'inactive',
            'ai_status': ai_status,
            'queue_status': {
                'scheduled_posts': scheduled_posts,
                'pending_comments': pending_comments,
            },
            'stats': {
                'total_posts': total_posts,
                'published_posts': published_posts,
                'today_posts': today_posts,
                'total_comments': total_comments,
                'total_views': total_views,
                'total_reactions': total_reactions,
                'fresh_news_today': fresh_news,
            },
            'next_post': {
                'scheduled_at': next_post.scheduled_at if next_post else None,
                'title': next_post.post.title if next_post and next_post.post else None,
            } if next_post else None,
            'errors_count': error_count,
            'timestamp': now.isoformat(),
        })


from django.db import models


class HealthCheckView(APIView):
    """System health check."""

    def get(self, request):
        checks = {}

        # Database
        try:
            from django.db import connection
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
            checks['database'] = 'ok'
        except Exception as e:
            checks['database'] = f'error: {str(e)}'

        # Redis
        try:
            from django.core.cache import cache
            cache.set('health_check', 'ok', 10)
            if cache.get('health_check') == 'ok':
                checks['redis'] = 'ok'
            else:
                checks['redis'] = 'error: value mismatch'
        except Exception as e:
            checks['redis'] = f'error: {str(e)}'

        # Celery
        try:
            from celery import current_app
            inspector = current_app.control.inspect()
            active = inspector.active()
            if active:
                checks['celery'] = 'ok'
            else:
                checks['celery'] = 'warning: no active workers'
        except Exception as e:
            checks['celery'] = f'error: {str(e)}'

        # Telegram
        try:
            import httpx
            from decouple import config
            token = config('BOT_TOKEN')
            resp = httpx.get(f'https://api.telegram.org/bot{token}/getMe')
            if resp.status_code == 200:
                checks['telegram'] = 'ok'
            else:
                checks['telegram'] = f'error: status {resp.status_code}'
        except Exception as e:
            checks['telegram'] = f'error: {str(e)}'

        all_ok = all(v == 'ok' for v in checks.values())
        return Response({
            'status': 'healthy' if all_ok else 'degraded',
            'checks': checks,
        }, status=status.HTTP_200_OK if all_ok else status.HTTP_503_SERVICE_UNAVAILABLE)


class BotStatusView(APIView):
    """Get and update bot status."""

    def get(self, request):
        bot_status, _ = BotStatus.objects.get_or_create(id=1)
        return Response({
            'is_active': bot_status.is_active,
            'last_activity': bot_status.last_activity,
            'posts_today': bot_status.posts_today,
            'errors_today': bot_status.errors_today,
        })

    def post(self, request):
        bot_status, _ = BotStatus.objects.get_or_create(id=1)
        action = request.data.get('action')
        if action == 'start':
            bot_status.is_active = True
        elif action == 'stop':
            bot_status.is_active = False
        bot_status.save()
        return Response({'is_active': bot_status.is_active})


from rest_framework.permissions import IsAdminUser


class SystemSettingsView(APIView):
    """System-wide settings management."""

    def get(self, request):
        from apps.scheduler.models import ScheduleConfig
        config, _ = ScheduleConfig.objects.get_or_create(id=1)
        return Response({
            'daily_post_count': config.daily_post_count,
            'post_times': config.post_times,
            'ai_provider': config.ai_provider,
            'image_provider': config.image_provider,
            'language': config.language,
            'tone': config.tone,
            'categories': config.categories,
        })

    def put(self, request):
        from apps.scheduler.models import ScheduleConfig
        config, _ = ScheduleConfig.objects.get_or_create(id=1)
        for field in ['daily_post_count', 'post_times', 'ai_provider',
                       'image_provider', 'language', 'tone', 'categories']:
            if field in request.data:
                setattr(config, field, request.data[field])
        config.save()
        return Response({'status': 'updated'})
