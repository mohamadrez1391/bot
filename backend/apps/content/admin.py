from django.contrib import admin
from .models import Post, Category, PostRevision


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'is_active', 'post_count')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'status', 'quality_score', 'published_at')
    list_filter = ('status', 'category')
    search_fields = ('title', 'content')
    date_hierarchy = 'published_at'


@admin.register(PostRevision)
class PostRevisionAdmin(admin.ModelAdmin):
    list_display = ('post', 'version', 'change_reason', 'created_at')
