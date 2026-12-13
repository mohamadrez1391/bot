"""
News app views.
"""
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Q

from .models import NewsSource, NewsArticle
from .serializers import NewsSourceSerializer, NewsArticleSerializer, NewsArticleListSerializer
from .services import NewsService
from .tasks import fetch_all_news


class NewsArticleListView(generics.ListAPIView):
    """List all news articles with filtering."""
    serializer_class = NewsArticleListSerializer

    def get_queryset(self):
        qs = NewsArticle.objects.all()
        category = self.request.query_params.get('category')
        is_used = self.request.query_params.get('is_used')
        search = self.request.query_params.get('search')

        if category:
            qs = qs.filter(category=category)
        if is_used is not None:
            qs = qs.filter(is_used=is_used.lower() == 'true')
        if search:
            qs = qs.filter(Q(title__icontains=search) | Q(summary__icontains=search))

        return qs


class NewsArticleDetailView(generics.RetrieveAPIView):
    """Get a specific news article."""
    queryset = NewsArticle.objects.all()
    serializer_class = NewsArticleSerializer


class NewsSourceListView(generics.ListAPIView):
    """List all news sources."""
    queryset = NewsSource.objects.all()
    serializer_class = NewsSourceSerializer


class NewsSourceCreateView(generics.CreateAPIView):
    """Create a new news source."""
    queryset = NewsSource.objects.all()
    serializer_class = NewsSourceSerializer


class FetchNewsView(APIView):
    """Trigger news fetching."""

    def post(self, request):
        category = request.data.get('category')
        task = fetch_all_news.delay(category)
        return Response({
            'status': 'fetching',
            'task_id': task.id,
            'category': category or 'all',
        })


class FreshNewsView(APIView):
    """Get fresh, unused news articles."""

    def get(self, request):
        category = request.query_params.get('category')
        limit = int(request.query_params.get('limit', 10))
        articles = NewsService.get_fresh_news(category, limit)
        serializer = NewsArticleListSerializer(articles, many=True)
        return Response(serializer.data)
