from django.contrib import admin
from .models import BotStatus, TelegramMessage, TelegramCallback


@admin.register(BotStatus)
class BotStatusAdmin(admin.ModelAdmin):
    list_display = ('is_active', 'posts_today', 'errors_today', 'last_activity')


@admin.register(TelegramMessage)
class TelegramMessageAdmin(admin.ModelAdmin):
    list_display = ('message_id', 'channel', 'text_preview', 'media_type', 'views', 'sent_at')
    list_filter = ('media_type', 'channel')
    search_fields = ('text',)
    date_hierarchy = 'sent_at'

    def text_preview(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text


@admin.register(TelegramCallback)
class TelegramCallbackAdmin(admin.ModelAdmin):
    list_display = ('callback_id', 'user_id', 'username', 'data', 'answered')
    list_filter = ('answered',)
