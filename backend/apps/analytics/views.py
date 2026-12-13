"""
Analytics app views.
"""
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Sum, Avg, Count
from django.utils import timezone
from datetime import timedelta

from .models import PostAnalytics, ChannelAnalytics, PerformanceReport
from .serializers import PostAnalyticsSerializer, ChannelAnalyticsSerializer, PerformanceReportSerializer


class PostAnalyticsListView(generics.ListAPIView):
    """List post analytics."""
    queryset = PostAnalytics.objects.select_related('post').all()
    serializer_class = PostAnalyticsSerializer


class ChannelAnalyticsView(generics.ListAPIView):
    """List channel analytics."""
    queryset = ChannelAnalytics.objects.all()
    serializer_class = ChannelAnalyticsSerializer


class PerformanceReportListView(generics.ListAPIView):
    """List performance reports."""
    queryset = PerformanceReport.objects.all()
    serializer_class = PerformanceReportSerializer


class GenerateReportView(APIView):
    """Generate a new performance report."""

    def post(self, request):
        period = request.data.get('period', 'weekly')
        from .tasks import generate_performance_report
        task = generate_performance_report.delay(period)
        return Response({
            'status': 'generating',
            'task_id': task.id,
            'period': period,
        })


class AnalyticsDashboardView(APIView):
    """Dashboard analytics overview."""

    def get(self, request):
        now = timezone.now()
        today = now.date()
        week_ago = now - timedelta(days=7)
        month_ago = now - timedelta(days=30)

        from apps.content.models import Post

        # Post stats
        total_posts = Post.objects.count()
        published_posts = Post.objects.filter(status='published').count()
        today_posts = Post.objects.filter(published_at__date=today).count()
        week_posts = Post.objects.filter(published_at__gte=week_ago).count()

        # Engagement stats
        total_views = Post.objects.aggregate(total=Sum('views'))['total'] or 0
        total_reactions = Post.objects.aggregate(total=Sum('reactions'))['total'] or 0
        total_comments = Post.objects.aggregate(total=Sum('comments_count'))['total'] or 0

        # Weekly engagement
        week_views = Post.objects.filter(
            published_at__gte=week_ago
        ).aggregate(total=Sum('views'))['total'] or 0

        # Top posts
        top_posts = list(Post.objects.filter(
            status='published'
        ).order_by('-views')[:5].values('id', 'title', 'views', 'reactions'))

        # Daily trend (last 7 days)
        daily_trend = []
        for i in range(7):
            day = today - timedelta(days=i)
            day_posts = Post.objects.filter(published_at__date=day)
            daily_trend.append({
                'date': day.isoformat(),
                'posts': day_posts.count(),
                'views': day_posts.aggregate(total=Sum('views'))['total'] or 0,
            })

        return Response({
            'posts': {
                'total': total_posts,
                'published': published_posts,
                'today': today_posts,
                'this_week': week_posts,
            },
            'engagement': {
                'total_views': total_views,
                'total_reactions': total_reactions,
                'total_comments': total_comments,
                'week_views': week_views,
            },
            'top_posts': top_posts,
            'daily_trend': daily_trend,
        })
