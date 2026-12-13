from django.contrib import admin
from .models import PostAnalytics, ChannelAnalytics, PerformanceReport


@admin.register(PostAnalytics)
class PostAnalyticsAdmin(admin.ModelAdmin):
    list_display = ('post', 'views', 'reactions', 'comments', 'engagement_rate')
    search_fields = ('post__title',)


@admin.register(ChannelAnalytics)
class ChannelAnalyticsAdmin(admin.ModelAdmin):
    list_display = ('date', 'subscriber_count', 'total_views', 'posts_published')


@admin.register(PerformanceReport)
class PerformanceReportAdmin(admin.ModelAdmin):
    list_display = ('period_type', 'start_date', 'end_date', 'summary')
    list_filter = ('period_type',)
