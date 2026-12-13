"""
Comments app views.
"""
import asyncio
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import Comment, CommentPolicy
from .serializers import CommentSerializer, CommentListSerializer, CommentPolicySerializer
from .services import CommentService


class CommentListView(generics.ListAPIView):
    """List all comments."""
    serializer_class = CommentListSerializer

    def get_queryset(self):
        qs = Comment.objects.select_related('post').all()
        post_id = self.request.query_params.get('post_id')
        sentiment = self.request.query_params.get('sentiment')
        is_replied = self.request.query_params.get('is_replied')

        if post_id:
            qs = qs.filter(post_id=post_id)
        if sentiment:
            qs = qs.filter(sentiment=sentiment)
        if is_replied is not None:
            qs = qs.filter(is_replied=is_replied.lower() == 'true')

        return qs


class CommentDetailView(generics.RetrieveAPIView):
    """Get comment details."""
    queryset = Comment.objects.select_related('post').all()
    serializer_class = CommentSerializer


class CommentReplyView(APIView):
    """Generate and send AI reply to a comment."""

    def post(self, request, pk):
        try:
            comment = Comment.objects.get(id=pk)
        except Comment.DoesNotExist:
            return Response({'error': 'Comment not found'}, status=status.HTTP_404_NOT_FOUND)

        service = CommentService()
        success = asyncio.run(service.reply_to_comment(comment.id))

        if success:
            comment.refresh_from_db()
            return Response({
                'status': 'replied',
                'reply': comment.reply_text,
            })
        return Response({'error': 'Failed to generate reply'},
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class PendingCommentsView(APIView):
    """Get and reply to pending comments."""

    def get(self, request):
        service = CommentService()
        pending = service.get_pending_comments()
        serializer = CommentListSerializer(pending, many=True)
        return Response(serializer.data)

    def post(self, request):
        service = CommentService()
        count = asyncio.run(service.reply_to_pending_comments())
        return Response({'replied_count': count})


class CommentStatsView(APIView):
    """Get comment statistics."""

    def get(self, request):
        service = CommentService()
        stats = service.get_stats()
        return Response(stats)


class CommentPolicyListView(generics.ListAPIView):
    """List comment policies."""
    queryset = CommentPolicy.objects.all()
    serializer_class = CommentPolicySerializer


class CommentPolicyCreateView(generics.CreateAPIView):
    """Create a comment policy."""
    queryset = CommentPolicy.objects.all()
    serializer_class = CommentPolicySerializer
