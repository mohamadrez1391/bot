"""
Tests for Comments app.
"""
import pytest
from django.test import TestCase
from django.utils import timezone
from apps.comments.models import Comment, CommentPolicy
from apps.comments.services import CommentService
from apps.content.models import Post


class CommentTest(TestCase):
    """Test Comment model."""

    def setUp(self):
        self.post = Post.objects.create(
            title="Test Post",
            content="Test content",
        )

    def test_create_comment(self):
        comment = Comment.objects.create(
            post=self.post,
            telegram_message_id=123456,
            user_id=789,
            username="testuser",
            text="Great post!",
        )
        self.assertEqual(comment.text, "Great post!")
        self.assertFalse(comment.is_replied)

    def test_comment_with_sentiment(self):
        comment = Comment.objects.create(
            post=self.post,
            telegram_message_id=123,
            user_id=456,
            username="user",
            text="Thanks!",
            sentiment="positive",
            intent="feedback",
        )
        self.assertEqual(comment.sentiment, "positive")


class CommentPolicyTest(TestCase):
    """Test Comment Policy model."""

    def test_keyword_policy(self):
        policy = CommentPolicy.objects.create(
            keyword="price",
            response_template="Our pricing is available on our website.",
            priority=1,
        )
        self.assertEqual(policy.keyword, "price")
        self.assertTrue(policy.is_active)

    def test_pattern_policy(self):
        policy = CommentPolicy.objects.create(
            pattern=r"(?i)\b(hi|hello|hey)\b",
            response_template="Hello! Thanks for reaching out.",
        )
        self.assertIn("hi", policy.pattern)


class CommentServiceTest(TestCase):
    """Test Comment Service."""

    def setUp(self):
        self.post = Post.objects.create(
            title="Test Post",
            content="Test content",
        )

    def test_check_policies_keyword(self):
        service = CommentService()

        CommentPolicy.objects.create(
            keyword="price",
            response_template="Check our pricing page.",
            is_active=True,
        )

        # Should match
        result = service._check_policies("What's the price?")
        self.assertEqual(result, "Check our pricing page.")

        # Should not match
        result = service._check_policies("Great post!")
        self.assertIsNone(result)

    def test_check_policies_pattern(self):
        service = CommentService()

        CommentPolicy.objects.create(
            pattern=r"(?i)\b(hi|hello)\b",
            response_template="Hello there!",
            is_active=True,
        )

        result = service._check_policies("Hi, how are you?")
        self.assertEqual(result, "Hello there!")
