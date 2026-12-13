"""
AI app serializers.
"""
from rest_framework import serializers
from .models import AIProviderConfig, AIUsageLog, AIUsageStats


class AIProviderConfigSerializer(serializers.ModelSerializer):
    health_status = serializers.SerializerMethodField()

    class Meta:
        model = AIProviderConfig
        fields = '__all__'
        extra_kwargs = {'api_key': {'write_only': True}}

    def get_health_status(self, obj):
        return 'unknown'


class AIProviderConfigListSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIProviderConfig
        fields = ('id', 'name', 'provider_type', 'model_name', 'is_active', 'priority')


class AIUsageLogSerializer(serializers.ModelSerializer):
    provider_name = serializers.CharField(source='provider.name', read_only=True)

    class Meta:
        model = AIUsageLog
        fields = '__all__'


class AIUsageStatsSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIUsageStats
        fields = '__all__'


class AIGeneratePostSerializer(serializers.Serializer):
    topic = serializers.CharField(max_length=500)
    news_context = serializers.CharField(required=False, default='')
    style = serializers.ChoiceField(
        choices=['professional', 'casual', 'informative', 'engaging'],
        default='professional'
    )
    language = serializers.ChoiceField(
        choices=['en', 'fa', 'ar'],
        default='en'
    )


class AIReplyCommentSerializer(serializers.Serializer):
    comment = serializers.CharField()
    post_context = serializers.CharField(required=False, default='')
    channel_context = serializers.CharField(required=False, default='')
