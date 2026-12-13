"""
Content service layer - content generation pipeline.
"""
import logging
from typing import Optional, List
from datetime import timedelta
from django.utils import timezone
from django.db import transaction

from apps.ai.services import AIService
from apps.news.services import NewsService
from apps.telegram.services import TelegramBotService
from apps.images.services import ImageService

from .models import Post, Category, PostRevision

logger = logging.getLogger(__name__)


class ContentService:
    """Orchestrates the content generation pipeline."""

    def __init__(self):
        self.ai_service = AIService()
        self.news_service = NewsService()
        self.telegram_service = TelegramBotService()
        self.image_service = ImageService()

    @transaction.atomic
    def create_post(self, title: str, content: str, **kwargs) -> Post:
        """Create a new post with revision tracking."""
        post = Post.objects.create(
            title=title,
            content=content,
            summary=kwargs.get('summary', ''),
            category=kwargs.get('category'),
            tags=kwargs.get('tags', []),
            hashtags=kwargs.get('hashtags', []),
            image_url=kwargs.get('image_url'),
            image_prompt=kwargs.get('image_prompt'),
            source_article=kwargs.get('source_article'),
            ai_provider_used=kwargs.get('ai_provider_used'),
            ai_model_used=kwargs.get('ai_model_used'),
            generation_prompt=kwargs.get('generation_prompt'),
            generation_response=kwargs.get('generation_response'),
            quality_score=kwargs.get('quality_score'),
            status=Post.DRAFT,
        )

        # Create initial revision
        PostRevision.objects.create(
            post=post,
            version=1,
            title=title,
            content=content,
            change_reason='Initial creation',
        )

        logger.info(f"Created post: {post.id} - {title[:50]}")
        return post

    async def generate_post_from_news(self, category: Optional[str] = None) -> Optional[Post]:
        """Generate a post from fresh news."""
        # 1. Get fresh news
        news_articles = self.news_service.get_fresh_news(category, limit=5)
        if not news_articles:
            logger.warning("No fresh news articles found")
            return None

        # Select best article (highest reliability)
        article = max(news_articles, key=lambda a: a.reliability_score)

        # 2. Generate post content
        news_context = f"Title: {article.title}\nSummary: {article.summary}\nContent: {article.content}"
        response = await self.ai_service.generate_post(
            topic=article.title,
            news_context=news_context,
        )

        if not response.success:
            logger.error(f"AI generation failed: {response.error}")
            return None

        # 3. Parse generated content
        lines = response.content.strip().split('\n')
        title = lines[0].replace('#', '').strip() if lines else article.title
        content = '\n'.join(lines[1:]).strip() if len(lines) > 1 else response.content

        # 4. Check for duplicates
        recent_posts = list(Post.objects.filter(
            status__in=[Post.PUBLISHED, Post.SCHEDULED]
        ).order_by('-created_at')[:10].values_list('content', flat=True))

        if recent_posts:
            dup_check = await self.ai_service.check_duplicate(content, recent_posts)
            if dup_check.success:
                import json
                try:
                    dup_result = json.loads(dup_check.content)
                    if dup_result.get('is_duplicate', False):
                        logger.warning(f"Generated content is duplicate (score: {dup_result.get('similarity_score')})")
                        return None
                except json.JSONDecodeError:
                    pass

        # 5. Generate image
        image_prompt_response = await self.ai_service.generate_image_prompt(title)
        image_url = None
        if image_prompt_response.success:
            image_result = await self.image_service.generate_or_find(
                image_prompt_response.content,
                article.image_url,
            )
            if image_result:
                image_url = image_result

        # 6. Create post
        post = self.create_post(
            title=title,
            content=content,
            summary=article.summary[:200],
            category=Category.objects.filter(slug=article.category).first(),
            tags=article.tags,
            hashtags=self._extract_hashtags(content),
            image_url=image_url,
            image_prompt=image_prompt_response.content if image_prompt_response.success else '',
            source_article=article,
            ai_provider_used=response.model,
            ai_model_used=response.model,
            generation_prompt=f"Topic: {article.title}",
            generation_response=response.content,
            quality_score=8.0,  # Default score
        )

        # 7. Mark news as used
        self.news_service.mark_as_used([article.id])

        return post

    async def generate_custom_post(
        self,
        topic: str,
        style: str = 'professional',
        language: str = 'en',
        with_image: bool = True,
    ) -> Optional[Post]:
        """Generate a custom post on any topic."""
        response = await self.ai_service.generate_post(
            topic=topic,
            style=style,
            language=language,
        )

        if not response.success:
            return None

        lines = response.content.strip().split('\n')
        title = lines[0].replace('#', '').strip() if lines else topic
        content = '\n'.join(lines[1:]).strip()

        image_url = None
        if with_image:
            img_prompt = await self.ai_service.generate_image_prompt(title)
            if img_prompt.success:
                img_result = await self.image_service.generate_or_find(img_prompt.content)
                if img_result:
                    image_url = img_result

        return self.create_post(
            title=title,
            content=content,
            image_url=image_url,
            ai_provider_used=response.model,
            ai_model_used=response.model,
            quality_score=7.5,
        )

    async def publish_post(self, post: Post) -> bool:
        """Publish a post to Telegram channel."""
        try:
            # Format message
            message = self._format_telegram_message(post)

            # Send with or without image
            if post.image_url:
                message_id = await self.telegram_service.send_photo(
                    photo=post.image_url,
                    caption=message,
                )
            else:
                message_id = await self.telegram_service.send_message(text=message)

            if message_id:
                post.status = Post.PUBLISHED
                post.telegram_message_id = message_id
                post.published_at = timezone.now()
                post.save(update_fields=[
                    'status', 'telegram_message_id', 'published_at'
                ])
                logger.info(f"Published post {post.id}: message_id={message_id}")
                return True
            else:
                post.status = Post.FAILED
                post.save(update_fields=['status'])
                return False

        except Exception as e:
            logger.error(f"Error publishing post {post.id}: {e}")
            post.status = Post.FAILED
            post.save(update_fields=['status'])
            return False

    def schedule_post(self, post: Post, scheduled_at) -> bool:
        """Schedule a post for later publishing."""
        post.status = Post.SCHEDULED
        post.save(update_fields=['status'])

        from apps.scheduler.models import Schedule
        Schedule.objects.create(
            post=post,
            scheduled_at=scheduled_at,
            status='pending',
        )
        return True

    def _format_telegram_message(self, post: Post) -> str:
        """Format a post for Telegram."""
        parts = []

        # Title
        parts.append(f"📱 <b>{post.title}</b>")
        parts.append("")

        # Content
        parts.append(post.content)

        # Hashtags
        if post.hashtags:
            parts.append("")
            parts.append(" ".join(post.hashtags))

        # Source
        if post.source_article:
            parts.append("")
            parts.append(f"📰 Source: {post.source_article.source.name}")

        # Engagement prompt
        parts.append("")
        parts.append("💬 What do you think? Share your thoughts below!")
        parts.append("🔔 Follow for more tech updates!")

        return '\n'.join(parts)

    def _extract_hashtags(self, content: str) -> List[str]:
        """Extract hashtags from content."""
        words = content.split()
        return [w for w in words if w.startswith('#') and len(w) > 1]

    @transaction.atomic
    def update_post(self, post_id: int, **kwargs) -> Optional[Post]:
        """Update a post with revision tracking."""
        try:
            post = Post.objects.get(id=post_id)
            old_content = post.content

            for field, value in kwargs.items():
                if hasattr(post, field):
                    setattr(post, field, value)
            post.save()

            # Create revision if content changed
            if kwargs.get('content') and kwargs['content'] != old_content:
                last_version = post.revisions.first()
                version = (last_version.version + 1) if last_version else 1
                PostRevision.objects.create(
                    post=post,
                    version=version,
                    title=post.title,
                    content=post.content,
                    change_reason=kwargs.get('change_reason', 'Updated'),
                )

            return post
        except Post.DoesNotExist:
            return None

    def get_scheduled_posts(self) -> List[Post]:
        """Get all scheduled posts."""
        return list(Post.objects.filter(status=Post.SCHEDULED).order_by('created_at'))

    def get_published_posts(self, limit: int = 50) -> List[Post]:
        """Get published posts."""
        return list(Post.objects.filter(
            status=Post.PUBLISHED
        ).order_by('-published_at')[:limit])
