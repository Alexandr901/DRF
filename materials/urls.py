from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CourseViewSet, LessonViewSet, SubscriptionAPIView

# Регистрация ViewSet в роутере
router = DefaultRouter()
router.register(r'courses', CourseViewSet, basename='course')
router.register(r'lessons', LessonViewSet, basename='lesson')  # Добавляем LessonViewSet

urlpatterns = [
    # Маршруты для курсов и уроков (через ViewSet)
    path('', include(router.urls)),

    # Маршрут для подписок
    path('subscriptions/', SubscriptionAPIView.as_view(), name='subscription'),
]
