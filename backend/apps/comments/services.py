"""
Comments service layer - AI-powered comment management.
"""
import logging
import re
from typing import Optional, List
from django.utils import timezone
from django.db import transaction

from apps.ai.services import AIService
from apps.telegram.services import TelegramBotService

from .models import Comment, CommentPolicy

logger = logging.getLogger(__name__)


class CommentService:
    """Service for managing comments with AI replies."""

    def __init__(self):
        self.ai_service = AIService()
        self.telegram_service = TelegramBotService()

    @transaction.atomic
    def save_comment(
        self,
        post_id: int,
        telegram_message_id: int,
        user_id: int,
        username: str,
        text: str,
        user_display_name: str = '',
    ) -> Comment:
        """Save a new comment."""
        comment = Comment.objects.create(
            post_id=post_id,
            telegram_message_id=telegram_message_id,
            user_id=user_id,
            username=username,
            user_display_name=user_display_name,
            text=text,
        )
        logger.info(f"New comment from {username} on post {post_id}")
        return comment

    async def generate_reply(self, comment: Comment) -> Optional[str]:
        """Generate an AI reply to a comment."""
        # Check comment policies first
        policy_reply = self._check_policies(comment.text)
        if policy_reply:
            return policy_reply

        # Get post context
        post = comment.post
        post_context = f"Post title: {post.title}\nPost content: {post.content[:500]}"

        # Generate AI reply
        response = await self.ai_service.reply_to_comment(
            comment=comment.text,
            post_context=post_context,
        )

        if response.success:
            return response.content
        return None

    @transaction.atomic
    async def reply_to_comment(self, comment_id: int) -> bool:
        """Generate and send a reply to a comment."""
        try:
            comment = Comment.objects.get(id=comment_id)
            if comment.is_replied:
                return True

            reply_text = await self.generate_reply(comment)
            if not reply_text:
                return False

            # Send reply via Telegram
            reply_id = await self.telegram_service.reply_to_comment(
                chat_id=comment.user_id,
                message_id=comment.telegram_message_id,
                text=reply_text,
            )

            if reply_id:
                comment.is_replied = True
                comment.reply_message_id = reply_id
                comment.reply_text = reply_text
                comment.replied_at = timezone.now()
                comment.save(update_fields=[
                    'is_replied', 'reply_message_id', 'reply_text', 'replied_at'
                ])
                logger.info(f"Replied to comment {comment_id}")
                return True

            return False

        except Comment.DoesNotExist:
            logger.error(f"Comment {comment_id} not found")
            return False

    async def reply_to_pending_comments(self) -> int:
        """Reply to all pending comments."""
        pending = Comment.objects.filter(is_replied=False)
        replied_count = 0

        for comment in pending:
            try:
                success = await self.reply_to_comment(comment.id)
                if success:
                    replied_count += 1
            except Exception as e:
                logger.error(f"Error replying to comment {comment.id}: {e}")

        return replied_count

    def _check_policies(self, text: str) -> Optional[str]:
        """Check if text matches any comment policies."""
        policies = CommentPolicy.objects.filter(is_active=True)

        for policy in policies:
            # Check keyword match
            if policy.keyword and policy.keyword.lower() in text.lower():
                return policy.response_template

            # Check regex pattern
            if policy.pattern and re.search(policy.pattern, text, re.IGNORECASE):
                return policy.response_template

        return None

    def get_pending_comments(self) -> List[Comment]:
        """Get all comments awaiting reply."""
        return list(Comment.objects.filter(is_replied=False))

    def get_post_comments(self, post_id: int) -> List[Comment]:
        """Get all comments for a post."""
        return list(Comment.objects.filter(post_id=post_id))

    async def analyze_comment(self, comment: Comment) -> dict:
        """Analyze a comment's sentiment and intent."""
        # Simple keyword-based analysis (could be enhanced with AI)
        text_lower = comment.text.lower()

        # Sentiment
        positive_words = ['great', 'awesome', 'love', 'excellent', 'good', 'thanks', 'thank']
        negative_words = ['bad', 'hate', 'terrible', 'worst', 'poor', 'wrong', 'error']

        pos_count = sum(1 for w in positive_words if w in text_lower)
        neg_count = sum(1 for w in negative_words if w in text_lower)

        if pos_count > neg_count:
            sentiment = 'positive'
        elif neg_count > pos_count:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'

        # Intent
        if '?' in text or any(w in text_lower for w in ['how', 'what', 'why', 'when', 'where']):
            intent = 'question'
        elif any(w in text_lower for w in ['suggest', 'idea', 'should', 'could']):
            intent = 'suggestion'
        elif any(w in text_lower for w in ['problem', 'issue', 'bug', 'fix']):
            intent = 'complaint'
        else:
            intent = 'feedback'

        comment.sentiment = sentiment
        comment.intent = intent
        comment.save(update_fields=['sentiment', 'intent'])

        return {'sentiment': sentiment, 'intent': intent}

    def get_stats(self) -> dict:
        """Get comment statistics."""
        from django.db.models import Count, Q
        return {
            'total_comments': Comment.objects.count(),
            'pending_replies': Comment.objects.filter(is_replied=False).count(),
            'replied_comments': Comment.objects.filter(is_replied=True).count(),
            'sentiment_distribution': dict(
                Comment.objects.values_list('sentiment').annotate(count=Count('id')).values_list('sentiment', 'count')
            ),
            'intent_distribution': dict(
                Comment.objects.values_list('intent').annotate(count=Count('id')).values_list('intent', 'count')
            ),
        }
