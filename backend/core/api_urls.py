"""
Core API URLs - Dashboard and system endpoints.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    path('health/', views.HealthCheckView.as_view(), name='health-check'),
    path('bot/status/', views.BotStatusView.as_view(), name='bot-status'),
    path('settings/', views.SystemSettingsView.as_view(), name='system-settings'),
]
