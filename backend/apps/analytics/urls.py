"""
Analytics app URLs.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('posts/', views.PostAnalyticsListView.as_view(), name='post-analytics'),
    path('channel/', views.ChannelAnalyticsView.as_view(), name='channel-analytics'),
    path('reports/', views.PerformanceReportListView.as_view(), name='performance-reports'),
    path('reports/generate/', views.GenerateReportView.as_view(), name='generate-report'),
    path('dashboard/', views.AnalyticsDashboardView.as_view(), name='analytics-dashboard'),
]
