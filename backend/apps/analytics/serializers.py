"""
Analytics app serializers.
"""
from rest_framework import serializers
from .models import PostAnalytics, ChannelAnalytics, PerformanceReport


class PostAnalyticsSerializer(serializers.ModelSerializer):
    post_title = serializers.CharField(source='post.title', read_only=True)

    class Meta:
        model = PostAnalytics
        fields = '__all__'


class ChannelAnalyticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChannelAnalytics
        fields = '__all__'


class PerformanceReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = PerformanceReport
        fields = '__all__'
