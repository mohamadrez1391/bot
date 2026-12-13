"""
Integration tests for services.
"""
import pytest
from django.test import TestCase
from django.utils import timezone
from datetime import timedelta

from apps.content.services import ContentService
from apps.content.models import Post, Category
from apps.news.models import NewsSource, NewsArticle
from apps.comments.services import CommentService
from apps.comments.models import Comment, CommentPolicy


class ContentServiceIntegrationTest(TestCase):
    """Integration tests for Content Service."""

    def setUp(self):
        self.category = Category.objects.create(
            name="Technology",
            slug="technology",
        )
        self.service = ContentService()

    def test_create_post_with_revision(self):
        post = self.service.create_post(
            title="Integration Test Post",
            content="This is test content for integration testing.",
            category=self.category,
            tags=["test", "integration"],
        )

        self.assertIsNotNone(post)
        self.assertEqual(post.status, Post.DRAFT)
        self.assertEqual(post.title, "Integration Test Post")

        # Verify revision was created
        revision = post.revisions.first()
        self.assertIsNotNone(revision)
        self.assertEqual(revision.version, 1)

    def test_update_post_creates_revision(self):
        post = self.service.create_post(
            title="Original Title",
            content="Original content",
        )

        updated = self.service.update_post(
            post.id,
            title="Updated Title",
            content="Updated content",
            change_reason="Title update",
        )

        self.assertEqual(updated.title, "Updated Title")
        self.assertEqual(updated.revisions.count(), 2)

    def test_format_telegram_message(self):
        post = Post.objects.create(
            title="Test Title",
            content="Test content here",
            hashtags=["#tech", "#ai"],
        )

        message = self.service._format_telegram_message(post)

        self.assertIn("Test Title", message)
        self.assertIn("Test content here", message)
        self.assertIn("#tech", message)
        self.assertIn("#ai", message)


class CommentServiceIntegrationTest(TestCase):
    """Integration tests for Comment Service."""

    def setUp(self):
        self.post = Post.objects.create(
            title="Test Post",
            content="Test content",
        )
        self.service = CommentService()

    def test_save_comment(self):
        comment = self.service.save_comment(
            post_id=self.post.id,
            telegram_message_id=123456,
            user_id=789,
            username="testuser",
            text="Great article!",
        )

        self.assertIsNotNone(comment)
        self.assertEqual(comment.text, "Great article!")
        self.assertFalse(comment.is_replied)

    def test_analyze_comment_sentiment(self):
        comment = Comment.objects.create(
            post=self.post,
            telegram_message_id=123,
            user_id=456,
            username="user",
            text="This is awesome! Great work!",
        )

        result = self.service.analyze_comment(comment)

        self.assertEqual(result['sentiment'], 'positive')
        self.assertEqual(comment.sentiment, 'positive')

    def test_analyze_comment_negative(self):
        comment = Comment.objects.create(
            post=self.post,
            telegram_message_id=124,
            user_id=457,
            username="user2",
            text="This is terrible and wrong!",
        )

        result = self.service.analyze_comment(comment)

        self.assertEqual(result['sentiment'], 'negative')

    def test_analyze_comment_question(self):
        comment = Comment.objects.create(
            post=self.post,
            telegram_message_id=125,
            user_id=458,
            username="user3",
            text="How does this work?",
        )

        result = self.service.analyze_comment(comment)

        self.assertEqual(result['intent'], 'question')

    def test_policy_matching(self):
        CommentPolicy.objects.create(
            keyword="price",
            response_template="Check our pricing page!",
            is_active=True,
        )

        result = self.service._check_policies("What is the price?")
        self.assertEqual(result, "Check our pricing page!")

    def test_get_stats(self):
        Comment.objects.create(
            post=self.post,
            telegram_message_id=1,
            user_id=1,
            username="u1",
            text="Comment 1",
            sentiment="positive",
            is_replied=True,
        )
        Comment.objects.create(
            post=self.post,
            telegram_message_id=2,
            user_id=2,
            username="u2",
            text="Comment 2",
            is_replied=False,
        )

        stats = self.service.get_stats()

        self.assertEqual(stats['total_comments'], 2)
        self.assertEqual(stats['pending_replies'], 1)
        self.assertEqual(stats['replied_comments'], 1)
