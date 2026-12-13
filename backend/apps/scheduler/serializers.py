"""
Scheduler app serializers.
"""
from rest_framework import serializers
from .models import ScheduleConfig, Schedule, ScheduleOverride


class ScheduleConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScheduleConfig
        fields = '__all__'


class ScheduleSerializer(serializers.ModelSerializer):
    post_title = serializers.CharField(source='post.title', read_only=True)

    class Meta:
        model = Schedule
        fields = '__all__'
        read_only_fields = ('created_at', 'completed_at', 'error_message', 'retry_count')


class ScheduleOverrideSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScheduleOverride
        fields = '__all__'
