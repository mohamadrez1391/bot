from django.contrib import admin
from .models import ScheduleConfig, Schedule, ScheduleOverride


@admin.register(ScheduleConfig)
class ScheduleConfigAdmin(admin.ModelAdmin):
    list_display = ('daily_post_count', 'ai_provider', 'auto_publish')


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ('post', 'scheduled_at', 'status', 'retry_count')
    list_filter = ('status',)
    date_hierarchy = 'scheduled_at'


@admin.register(ScheduleOverride)
class ScheduleOverrideAdmin(admin.ModelAdmin):
    list_display = ('is_paused', 'reason', 'paused_at', 'resume_at')
