"""
Site/urls.py
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from APP.views import redirect_to_zapovednoe

urlpatterns = [
    path('admin/', admin.site.urls),
    path('auth/', include('APP.urls_auth')),
    path('', redirect_to_zapovednoe),  # Этот маршрут обрабатывает пустой путь
    path('<slug:settlement_slug>/', include('APP.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)