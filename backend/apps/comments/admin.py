from django.contrib import admin
from .models import Comment, CommentPolicy


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('username', 'text_preview', 'post', 'sentiment', 'intent', 'is_replied', 'created_at')
    list_filter = ('sentiment', 'intent', 'is_replied')
    search_fields = ('username', 'text')
    date_hierarchy = 'created_at'

    def text_preview(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text


@admin.register(CommentPolicy)
class CommentPolicyAdmin(admin.ModelAdmin):
    list_display = ('keyword', 'pattern', 'priority', 'is_active', 'use_ai')
    list_filter = ('is_active', 'use_ai')
