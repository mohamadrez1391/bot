"""
News serializers.
"""
from rest_framework import serializers
from .models import NewsSource, NewsArticle


class NewsSourceSerializer(serializers.ModelSerializer):
    article_count = serializers.SerializerMethodField()

    class Meta:
        model = NewsSource
        fields = '__all__'

    def get_article_count(self, obj):
        return obj.articles.count()


class NewsArticleSerializer(serializers.ModelSerializer):
    source_name = serializers.CharField(source='source.name', read_only=True)

    class Meta:
        model = NewsArticle
        fields = '__all__'
        read_only_fields = ('fetched_at', 'is_used', 'used_at')


class NewsArticleListSerializer(serializers.ModelSerializer):
    source_name = serializers.CharField(source='source.name', read_only=True)

    class Meta:
        model = NewsArticle
        fields = ('id', 'title', 'summary', 'category', 'tags', 'source_name',
                  'image_url', 'is_used', 'reliability_score', 'fetched_at')
