"""
Images app URLs.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('providers/', views.ImageProviderListView.as_view(), name='image-providers'),
    path('providers/<int:pk>/', views.ImageProviderDetailView.as_view(), name='image-provider-detail'),
    path('generate/', views.GenerateImageView.as_view(), name='generate-image'),
    path('history/', views.ImageHistoryView.as_view(), name='image-history'),
]
