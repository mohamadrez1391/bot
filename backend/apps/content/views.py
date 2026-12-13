"""
Content app views.
"""
import asyncio
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Count, Avg
from django.utils import timezone

from .models import Post, Category, PostRevision
from .serializers import (
    PostSerializer, PostListSerializer, PostRevisionSerializer,
    CategorySerializer, GeneratePostSerializer, PublishPostSerializer,
    GenerateFromNewsSerializer,
)
from .services import ContentService


class PostListView(generics.ListAPIView):
    """List all posts with filtering."""
    serializer_class = PostListSerializer

    def get_queryset(self):
        qs = Post.objects.select_related('category').all()
        status_filter = self.request.query_params.get('status')
        category = self.request.query_params.get('category')
        search = self.request.query_params.get('search')

        if status_filter:
            qs = qs.filter(status=status_filter)
        if category:
            qs = qs.filter(category__slug=category)
        if search:
            qs = qs.filter(title__icontains=search)

        return qs


class PostCreateView(generics.CreateAPIView):
    """Create a new post manually."""
    serializer_class = PostSerializer

    def perform_create(self, serializer):
        serializer.save(status=Post.DRAFT)


class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Post CRUD."""
    queryset = Post.objects.all()
    serializer_class = PostSerializer


class PostRevisionListView(generics.ListAPIView):
    """List revisions for a post."""
    serializer_class = PostRevisionSerializer

    def get_queryset(self):
        return PostRevision.objects.filter(post_id=self.kwargs['pk'])


class GeneratePostView(APIView):
    """Generate a post using AI."""

    def post(self, request):
        serializer = GeneratePostSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        service = ContentService()
        post = asyncio.run(service.generate_custom_post(
            topic=serializer.validated_data['topic'],
            style=serializer.validated_data.get('style', 'professional'),
            language=serializer.validated_data.get('language', 'en'),
            with_image=serializer.validated_data.get('with_image', True),
        ))

        if post:
            return Response(PostSerializer(post).data, status=status.HTTP_201_CREATED)
        return Response({'error': 'Failed to generate post'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class GenerateFromNewsView(APIView):
    """Generate a post from news."""

    def post(self, request):
        serializer = GenerateFromNewsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        service = ContentService()
        post = asyncio.run(service.generate_post_from_news(
            category=serializer.validated_data.get('category'),
        ))

        if post:
            return Response(PostSerializer(post).data, status=status.HTTP_201_CREATED)
        return Response({'error': 'No news available or generation failed'},
                       status=status.HTTP_400_BAD_REQUEST)


class PublishPostView(APIView):
    """Publish a post to Telegram."""

    def post(self, request):
        serializer = PublishPostSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            post = Post.objects.get(id=serializer.validated_data['post_id'])
        except Post.DoesNotExist:
            return Response({'error': 'Post not found'}, status=status.HTTP_404_NOT_FOUND)

        service = ContentService()
        scheduled_at = serializer.validated_data.get('scheduled_at')

        if scheduled_at:
            service.schedule_post(post, scheduled_at)
            return Response({'status': 'scheduled', 'scheduled_at': scheduled_at})

        success = asyncio.run(service.publish_post(post))
        if success:
            return Response({'status': 'published', 'message_id': post.telegram_message_id})
        return Response({'error': 'Publishing failed'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class CategoryListView(generics.ListAPIView):
    """List categories."""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class CategoryCreateView(generics.CreateAPIView):
    """Create a category."""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class ContentStatsView(APIView):
    """Content statistics."""

    def get(self, request):
        now = timezone.now()
        today = now.date()
        week_ago = now - timezone.timedelta(days=7)

        stats = {
            'total_posts': Post.objects.count(),
            'published_posts': Post.objects.filter(status=Post.PUBLISHED).count(),
            'scheduled_posts': Post.objects.filter(status=Post.SCHEDULED).count(),
            'draft_posts': Post.objects.filter(status=Post.DRAFT).count(),
            'today_posts': Post.objects.filter(published_at__date=today).count(),
            'week_posts': Post.objects.filter(published_at__gte=week_ago).count(),
            'avg_quality_score': Post.objects.filter(
                quality_score__isnull=False
            ).aggregate(avg=Avg('quality_score'))['avg'] or 0,
            'category_distribution': list(
                Category.objects.annotate(count=Count('post')).values('name', 'count')
            ),
        }
        return Response(stats)
