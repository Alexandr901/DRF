"""
Главная URL конфигурация для проекта LMS.

Содержит маршруты для:
- Административной панели Django
- API эндпоинтов
- Медиа файлов в режиме разработки
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    # Редирект с корня на API
    path("", RedirectView.as_view(url="/api/", permanent=False)),
    path("admin/", admin.site.urls),  # Административная панель
    path("api/", include("materials.urls")),  # API маршруты материалов
    path("api/users/", include("users.urls")),  # API маршруты пользователей
]

# Обслуживание медиа файлов в режиме разработки
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
