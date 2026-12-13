"""
URL configuration for config project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('core.api_urls')),
    path('api/news/', include('apps.news.urls')),
    path('api/telegram/', include('apps.telegram.urls')),
    path('api/scheduler/', include('apps.scheduler.urls')),
    path('api/ai/', include('apps.ai.urls')),
    path('api/images/', include('apps.images.urls')),
    path('api/analytics/', include('apps.analytics.urls')),
    path('api/comments/', include('apps.comments.urls')),
    path('api/users/', include('apps.users.urls')),
    path('api/content/', include('apps.content.urls')),
    # Schema
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
