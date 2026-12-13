"""
Telegram app serializers.
"""
from rest_framework import serializers
from .models import BotStatus, TelegramMessage, TelegramCallback


class BotStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = BotStatus
        fields = '__all__'


class TelegramMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = TelegramMessage
        fields = '__all__'
        read_only_fields = ('sent_at',)


class TelegramCallbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = TelegramCallback
        fields = '__all__'
