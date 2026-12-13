"""
Telegram app URLs.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('status/', views.BotStatusView.as_view(), name='telegram-bot-status'),
    path('send/', views.SendMessageView.as_view(), name='telegram-send'),
    path('messages/', views.MessageListView.as_view(), name='telegram-messages'),
    path('health/', views.BotHealthCheckView.as_view(), name='telegram-health'),
    path('control/', views.BotControlView.as_view(), name='telegram-control'),
]
