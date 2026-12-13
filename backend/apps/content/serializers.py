"""
Content app serializers.
"""
from rest_framework import serializers
from .models import Post, Category, PostRevision


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class PostSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Post
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at', 'published_at',
                           'views', 'reactions', 'comments_count', 'shares')


class PostListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Post
        fields = ('id', 'title', 'summary', 'category_name', 'status',
                 'image_url', 'quality_score', 'published_at', 'created_at')


class PostRevisionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostRevision
        fields = '__all__'


class GeneratePostSerializer(serializers.Serializer):
    topic = serializers.CharField(max_length=500)
    style = serializers.ChoiceField(
        choices=['professional', 'casual', 'informative', 'engaging'],
        default='professional'
    )
    language = serializers.ChoiceField(
        choices=['en', 'fa', 'ar'],
        default='en'
    )
    with_image = serializers.BooleanField(default=True)


class PublishPostSerializer(serializers.Serializer):
    post_id = serializers.IntegerField()
    scheduled_at = serializers.DateTimeField(required=False)


class GenerateFromNewsSerializer(serializers.Serializer):
    category = serializers.ChoiceField(
        choices=[
            ('technology', 'Technology'),
            ('ai', 'AI'),
            ('programming', 'Programming'),
            ('django', 'Django'),
            ('python', 'Python'),
            ('react', 'React'),
            ('security', 'Security'),
            ('gaming', 'Gaming'),
            ('startup', 'Startup'),
            ('tools', 'Tools'),
            ('fastapi', 'FastAPI'),
        ],
        required=False,
    )
