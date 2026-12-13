from django.contrib import admin
from .models import NewsSource, NewsArticle


@admin.register(NewsSource)
class NewsSourceAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'source_type', 'is_active', 'reliability_score', 'last_fetched')
    list_filter = ('category', 'source_type', 'is_active')
    search_fields = ('name', 'url')


@admin.register(NewsArticle)
class NewsArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'source', 'category', 'is_used', 'fetched_at')
    list_filter = ('category', 'is_used', 'language')
    search_fields = ('title', 'summary')
    date_hierarchy = 'fetched_at'
