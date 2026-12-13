"""
News app URLs.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('', views.NewsArticleListView.as_view(), name='news-list'),
    path('sources/', views.NewsSourceListView.as_view(), name='news-sources'),
    path('sources/create/', views.NewsSourceCreateView.as_view(), name='news-source-create'),
    path('<int:pk>/', views.NewsArticleDetailView.as_view(), name='news-detail'),
    path('fetch/', views.FetchNewsView.as_view(), name='news-fetch'),
    path('fresh/', views.FreshNewsView.as_view(), name='news-fresh'),
]
