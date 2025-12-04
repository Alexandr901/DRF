"""
Главная URL конфигурация для проекта LMS.

Содержит маршруты для:
- Административной панели Django
- API эндпоинтов
- Документации API
- Медиа файлов в режиме разработки
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

# Импорты для документации
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

urlpatterns = [
    # Редирект с корня на документацию Swagger
    path("", RedirectView.as_view(url="/api/docs/", permanent=False)),
    # Административная панель Django
    path("admin/", admin.site.urls),
    # API маршруты приложений
    path("api/", include("materials.urls")),
    path("api/users/", include("users.urls")),
    # Документация API
    # 1. Генерация схемы OpenAPI
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    # 2. Swagger UI - интерактивная документация
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    # 3. ReDoc - альтернативная документация
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
]

# Обслуживание медиа файлов в режиме разработки
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
