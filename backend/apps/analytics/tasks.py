"""
Analytics Celery tasks.
"""
from celery import shared_task
import logging
from datetime import timedelta
from django.utils import timezone
from django.db.models import Sum, Avg

logger = logging.getLogger(__name__)


@shared_task(name='apps.analytics.tasks.update_all_analytics')
def update_all_analytics():
    """Update analytics for all published posts."""
    from apps.content.models import Post
    from apps.telegram.services import TelegramBotService
    from .models import PostAnalytics, ChannelAnalytics
    import asyncio

    service = TelegramBotService()
    published_posts = Post.objects.filter(status='published')

    for post in published_posts:
        if post.telegram_message_id:
            views = asyncio.run(service.get_message_views(
                settings.TELEGRAM_CHANNEL_ID,
                post.telegram_message_id
            ))
            if views:
                post.views = views
                post.save(update_fields=['views'])

                # Update or create analytics
                analytics, _ = PostAnalytics.objects.get_or_create(post=post)
                analytics.views = views
                analytics.calculate_engagement_rate()

    # Update channel analytics
    today = timezone.now().date()
    channel_stats, _ = ChannelAnalytics.objects.get_or_create(date=today)
    channel_stats.posts_published = published_posts.filter(
        published_at__date=today
    ).count()
    channel_stats.total_views = PostAnalytics.objects.filter(
        post__published_at__date=today
    ).aggregate(total=Sum('views'))['total'] or 0
    channel_stats.save()

    return f"Updated analytics for {published_posts.count()} posts"


@shared_task
def generate_performance_report(period: str = 'weekly'):
    """Generate a performance report."""
    from apps.ai.services import AIService
    from .models import PostAnalytics, PerformanceReport
    from apps.content.models import Post

    now = timezone.now()
    if period == 'weekly':
        start_date = now - timedelta(days=7)
    elif period == 'monthly':
        start_date = now - timedelta(days=30)
    else:
        start_date = now - timedelta(days=1)

    posts = Post.objects.filter(
        status='published',
        published_at__gte=start_date
    )

    total_views = posts.aggregate(total=Sum('views'))['total'] or 0
    total_reactions = posts.aggregate(total=Sum('reactions'))['total'] or 0
    total_comments = posts.aggregate(total=Sum('comments_count'))['total'] or 0
    avg_quality = posts.aggregate(avg=Avg('quality_score'))['avg'] or 0

    metrics = {
        'total_posts': posts.count(),
        'total_views': total_views,
        'total_reactions': total_reactions,
        'total_comments': total_comments,
        'avg_quality_score': round(avg_quality, 2),
    }

    # AI analysis
    ai_service = AIService()
    import asyncio
    analysis = asyncio.run(ai_service.analyze_content(
        f"Performance metrics for the last {period}:\n{str(metrics)}"
    ))

    report = PerformanceReport.objects.create(
        period_type=period,
        start_date=start_date.date(),
        end_date=now.date(),
        summary=f"Published {posts.count()} posts with {total_views} total views",
        metrics=metrics,
        ai_analysis=analysis.content if analysis.success else '',
    )

    return f"Generated {period} report: {report.id}"
