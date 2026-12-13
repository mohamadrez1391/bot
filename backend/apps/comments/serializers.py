"""
Comments app serializers.
"""
from rest_framework import serializers
from .models import Comment, CommentPolicy


class CommentSerializer(serializers.ModelSerializer):
    post_title = serializers.CharField(source='post.title', read_only=True)

    class Meta:
        model = Comment
        fields = '__all__'
        read_only_fields = ('created_at', 'is_replied', 'reply_message_id',
                           'reply_text', 'replied_at')


class CommentListSerializer(serializers.ModelSerializer):
    post_title = serializers.CharField(source='post.title', read_only=True)

    class Meta:
        model = Comment
        fields = ('id', 'post', 'post_title', 'username', 'text',
                 'sentiment', 'intent', 'is_replied', 'created_at')


class CommentPolicySerializer(serializers.ModelSerializer):
    class Meta:
        model = CommentPolicy
        fields = '__all__'
