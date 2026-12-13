"""
Tests for Content app.
"""
import pytest
from django.test import TestCase
from django.utils import timezone
from apps.content.models import Post, Category, PostRevision
from apps.news.models import NewsSource, NewsArticle


class CategoryTest(TestCase):
    """Test Category model."""

    def test_create_category(self):
        category = Category.objects.create(
            name="AI",
            slug="ai",
            description="Artificial Intelligence",
        )
        self.assertEqual(category.name, "AI")
        self.assertEqual(category.slug, "ai")
        self.assertTrue(category.is_active)

    def test_str_representation(self):
        category = Category.objects.create(name="Python", slug="python")
        self.assertEqual(str(category), "Python")


class PostTest(TestCase):
    """Test Post model."""

    def setUp(self):
        self.category = Category.objects.create(
            name="Tech",
            slug="tech",
        )

    def test_create_post(self):
        post = Post.objects.create(
            title="Test Post",
            content="Test content",
            category=self.category,
            status=Post.DRAFT,
        )
        self.assertEqual(post.title, "Test Post")
        self.assertEqual(post.status, Post.DRAFT)

    def test_post_with_tags(self):
        post = Post.objects.create(
            title="Tagged Post",
            content="Content",
            tags=["python", "django"],
            hashtags=["#python", "#django"],
        )
        self.assertEqual(len(post.tags), 2)
        self.assertEqual(len(post.hashtags), 2)

    def test_post_status_choices(self):
        self.assertEqual(Post.DRAFT, "draft")
        self.assertEqual(Post.PUBLISHED, "published")
        self.assertEqual(Post.SCHEDULED, "scheduled")


class PostRevisionTest(TestCase):
    """Test Post Revision model."""

    def test_create_revision(self):
        post = Post.objects.create(
            title="Original",
            content="Original content",
        )
        revision = PostRevision.objects.create(
            post=post,
            version=1,
            title="Original",
            content="Original content",
            change_reason="Initial creation",
        )
        self.assertEqual(revision.version, 1)
        self.assertEqual(revision.post, post)


class PostServiceTest(TestCase):
    """Test Content Service."""

    def setUp(self):
        self.category = Category.objects.create(
            name="AI",
            slug="ai",
        )

    def test_create_post(self):
        from apps.content.services import ContentService
        service = ContentService()

        post = service.create_post(
            title="Test Post",
            content="Test content",
            category=self.category,
        )

        self.assertIsNotNone(post)
        self.assertEqual(post.title, "Test Post")
        self.assertEqual(post.status, Post.DRAFT)

        # Check revision was created
        revision = post.revisions.first()
        self.assertIsNotNone(revision)
        self.assertEqual(revision.version, 1)
