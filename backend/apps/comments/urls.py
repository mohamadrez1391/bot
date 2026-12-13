"""
Comments app URLs.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('', views.CommentListView.as_view(), name='comment-list'),
    path('<int:pk>/', views.CommentDetailView.as_view(), name='comment-detail'),
    path('<int:pk>/reply/', views.CommentReplyView.as_view(), name='comment-reply'),
    path('pending/', views.PendingCommentsView.as_view(), name='pending-comments'),
    path('stats/', views.CommentStatsView.as_view(), name='comment-stats'),
    path('policies/', views.CommentPolicyListView.as_view(), name='comment-policies'),
    path('policies/create/', views.CommentPolicyCreateView.as_view(), name='comment-policy-create'),
]
