"""
URL конфигурация для приложения materials.

Содержит маршруты для:
- API операций с курсами (используя ViewSet)
- API операций с уроками (используя Generic views)
- API операций с подписками
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CourseViewSet,
    LessonListCreateView,
    LessonRetrieveUpdateDestroyView,
    SubscriptionAPIView, health_check,
)

# Регистрация ViewSet в роутере (только для курсов)
router = DefaultRouter()
router.register(r"courses", CourseViewSet, basename="course")

urlpatterns = [
    # Маршруты для курсов (через ViewSet)
    path("", include(router.urls)),
    # Маршруты для уроков (через Generic views)
    path("lessons/", LessonListCreateView.as_view(), name="lesson-list-create"),
    path(
        "lessons/<int:pk>/",
        LessonRetrieveUpdateDestroyView.as_view(),
        name="lesson-detail",
    ),
    # Маршрут для подписок
    path("subscriptions/", SubscriptionAPIView.as_view(), name="subscription"),
    path('health/', health_check, name='health-check'),
]

