"""
AI app URLs.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('providers/', views.AIProviderListView.as_view(), name='ai-providers'),
    path('providers/<int:pk>/', views.AIProviderDetailView.as_view(), name='ai-provider-detail'),
    path('generate/post/', views.AIGeneratePostView.as_view(), name='ai-generate-post'),
    path('generate/image/', views.AIGenerateImageView.as_view(), name='ai-generate-image'),
    path('generate/image-prompt/', views.AIGenerateImagePromptView.as_view(), name='ai-image-prompt'),
    path('reply/', views.AIReplyCommentView.as_view(), name='ai-reply'),
    path('analyze/', views.AIAnalyzeContentView.as_view(), name='ai-analyze'),
    path('health/', views.AIHealthCheckView.as_view(), name='ai-health'),
    path('usage/', views.AIUsageLogListView.as_view(), name='ai-usage'),
    path('stats/', views.AIUsageStatsView.as_view(), name='ai-stats'),
]
