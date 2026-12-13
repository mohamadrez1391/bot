from django.contrib import admin
from .models import ImageProvider, GeneratedImage


@admin.register(ImageProvider)
class ImageProviderAdmin(admin.ModelAdmin):
    list_display = ('name', 'provider_type', 'is_active', 'priority')


@admin.register(GeneratedImage)
class GeneratedImageAdmin(admin.ModelAdmin):
    list_display = ('prompt_preview', 'provider', 'is_generated', 'created_at')
    search_fields = ('prompt',)

    def prompt_preview(self, obj):
        return obj.prompt[:50] + '...' if len(obj.prompt) > 50 else obj.prompt
