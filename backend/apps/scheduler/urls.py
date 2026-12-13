"""
Scheduler app URLs.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('config/', views.ScheduleConfigView.as_view(), name='schedule-config'),
    path('', views.ScheduleListView.as_view(), name='schedule-list'),
    path('<int:pk>/', views.ScheduleDetailView.as_view(), name='schedule-detail'),
    path('pause/', views.PauseScheduleView.as_view(), name='schedule-pause'),
    path('resume/', views.ResumeScheduleView.as_view(), name='schedule-resume'),
    path('status/', views.ScheduleStatusView.as_view(), name='schedule-status'),
]
