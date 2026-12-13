"""
Content app URLs.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('posts/', views.PostListView.as_view(), name='post-list'),
    path('posts/create/', views.PostCreateView.as_view(), name='post-create'),
    path('posts/<int:pk>/', views.PostDetailView.as_view(), name='post-detail'),
    path('posts/<int:pk>/revisions/', views.PostRevisionListView.as_view(), name='post-revisions'),
    path('generate/', views.GeneratePostView.as_view(), name='generate-post'),
    path('generate/from-news/', views.GenerateFromNewsView.as_view(), name='generate-from-news'),
    path('publish/', views.PublishPostView.as_view(), name='publish-post'),
    path('categories/', views.CategoryListView.as_view(), name='category-list'),
    path('categories/create/', views.CategoryCreateView.as_view(), name='category-create'),
    path('stats/', views.ContentStatsView.as_view(), name='content-stats'),
]
