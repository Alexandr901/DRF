from rest_framework import viewsets, generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from .models import Course, Lesson, Subscription
from .serializers import CourseSerializer, LessonSerializer
from .permissions import CoursePermissions, LessonPermissions
from .paginators import LessonPaginator, CoursePaginator  # Импортируем пагинаторы
from drf_spectacular.utils import (
    extend_schema,
    extend_schema_view,
    OpenApiParameter,
    OpenApiTypes,
    OpenApiExample,
)
from drf_spectacular.types import OpenApiTypes


@extend_schema_view(
    list=extend_schema(
        summary="📚 Получить список курсов",
        description="""
        Возвращает список всех курсов с пагинацией.

        **Права доступа:** Только авторизованные пользователи

        **Особенности:**
        - Включает количество уроков в каждом курсе
        - Показывает статус подписки текущего пользователя
        - Поддерживает пагинацию
        """,
        parameters=[
            OpenApiParameter(
                name="page",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description="Номер страницы (начинается с 1)",
                examples=[
                    OpenApiExample("Пример 1", value=1),
                    OpenApiExample("Пример 2", value=2),
                ],
            ),
            OpenApiParameter(
                name="page_size",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description="Количество элементов на странице (максимум 20)",
                examples=[
                    OpenApiExample("5 элементов", value=5),
                    OpenApiExample("10 элементов", value=10),
                ],
            ),
        ],
        examples=[
            OpenApiExample(
                "Пример успешного ответа",
                value={
                    "count": 10,
                    "next": "http://localhost:8000/api/courses/?page=2",
                    "previous": None,
                    "results": [
                        {
                            "id": 1,
                            "title": "Python для начинающих",
                            "description": "Основы программирования на Python",
                            "lessons_count": 15,
                            "is_subscribed": True,
                        }
                    ],
                },
            )
        ],
    ),
    retrieve=extend_schema(
        summary="📖 Получить курс по ID",
        description="""
        Возвращает детальную информацию о курсе.

        **Права доступа:** Только авторизованные пользователи

        **Включает:**
        - Полную информацию о курсе
        - Список всех уроков курса
        - Количество уроков
        - Статус подписки текущего пользователя
        """,
        parameters=[
            OpenApiParameter(
                name="id",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.PATH,
                description="ID курса",
            ),
        ],
    ),
    create=extend_schema(
        summary="🆕 Создать новый курс",
        description="""
        Создает новый курс в системе.

        **Права доступа:** Авторизованные пользователи (кроме модераторов)

        **Примечание:** Созданный курс автоматически привязывается к текущему пользователю
        """,
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Название курса"},
                    "description": {"type": "string", "description": "Описание курса"},
                    "preview": {
                        "type": "string",
                        "format": "binary",
                        "description": "Превью изображение",
                    },
                },
                "required": ["title"],
            }
        },
        examples=[
            OpenApiExample(
                "Пример запроса",
                value={
                    "title": "Новый курс",
                    "description": "Описание нового курса",
                },
            )
        ],
    ),
    update=extend_schema(
        summary="✏️ Обновить курс",
        description="""
        Полное обновление информации о курсе.

        **Права доступа:** Владелец курса или модератор
        """,
    ),
    partial_update=extend_schema(
        summary="✏️ Частично обновить курс",
        description="""
        Частичное обновление информации о курсе.

        **Права доступа:** Владелец курса или модератор
        """,
    ),
    destroy=extend_schema(
        summary="🗑️ Удалить курс",
        description="""
        Удаляет курс из системы.

        **Права доступа:** Только владелец курса
        """,
    ),
)
class CourseViewSet(viewsets.ModelViewSet):
    """
    ViewSet для операций CRUD с моделью Course.
    """

    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated, CoursePermissions]
    pagination_class = CoursePaginator  # Добавляем пагинатор

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


@extend_schema_view(
    get=extend_schema(
        summary="📜 Получить список уроков",
        description="""
        Возвращает список всех уроков с пагинацией.

        **Права доступа:** Только авторизованные пользователи
        """,
        parameters=[
            OpenApiParameter(
                name="page",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description="Номер страницы",
            ),
            OpenApiParameter(
                name="page_size",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description="Количество элементов на странице (максимум 50)",
            ),
        ],
    ),
    post=extend_schema(
        summary="🆕 Создать новый урок",
        description="""
        Создает новый урок в системе.

        **Права доступа:** Авторизованные пользователи (кроме модераторов)

        **Валидация:**
        - Ссылка на видео должна вести только на youtube.com
        - Урок автоматически привязывается к текущему пользователю
        """,
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "description": {"type": "string"},
                    "course": {"type": "integer"},
                    "video_link": {"type": "string", "format": "uri"},
                },
                "required": ["title", "course"],
            }
        },
        examples=[
            OpenApiExample(
                "Пример запроса",
                value={
                    "title": "Новый урок",
                    "description": "Описание нового урока",
                    "course": 1,
                    "video_link": "https://www.youtube.com/watch?v=example",
                },
            )
        ],
    ),
)
class LessonListCreateView(generics.ListCreateAPIView):
    """
    API view для получения списка уроков и создания нового урока.
    """

    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, LessonPermissions]
    pagination_class = LessonPaginator  # Добавляем пагинатор

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    pass


@extend_schema_view(
    get=extend_schema(
        summary="📖 Получить урок по ID",
        description="Возвращает детальную информацию об уроке",
    ),
    put=extend_schema(
        summary="✏️ Обновить урок", description="Полное обновление информации об уроке"
    ),
    patch=extend_schema(
        summary="✏️ Частично обновить урок",
        description="Частичное обновление информации об уроке",
    ),
    delete=extend_schema(
        summary="🗑️ Удалить урок", description="Удаляет урок из системы"
    ),
)
class LessonRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    """
    API view для операций с конкретным уроком.
    """

    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, LessonPermissions]
    pass


@extend_schema(
    summary="🔔 Управление подпиской на курс",
    description="""
    Добавляет или удаляет подписку текущего пользователя на курс.

    **Права доступа:** Только авторизованные пользователи

    **Логика работы:**
    - Если подписка существует - она удаляется
    - Если подписки нет - она создается
    """,
    request={
        "application/json": {
            "type": "object",
            "properties": {
                "course_id": {
                    "type": "integer",
                    "description": "ID курса для подписки/отписки",
                }
            },
            "required": ["course_id"],
        }
    },
    responses={
        200: {
            "type": "object",
            "properties": {
                "message": {
                    "type": "string",
                    "description": "Сообщение о результате операции",
                    "examples": ["Подписка добавлена", "Подписка удалена"],
                }
            },
        },
        400: {"type": "object", "properties": {"error": {"type": "string"}}},
        404: {"type": "object", "properties": {"detail": {"type": "string"}}},
    },
    examples=[
        OpenApiExample(
            "Пример успешной подписки",
            value={"message": "Подписка добавлена"},
            response_only=True,
        ),
        OpenApiExample(
            "Пример успешной отписки",
            value={"message": "Подписка удалена"},
            response_only=True,
        ),
        OpenApiExample("Пример запроса", value={"course_id": 1}, request_only=True),
    ],
)
class SubscriptionAPIView(APIView):
    """
    APIView для управления подпиской на курс.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        user = request.user
        course_id = request.data.get("course_id")

        if not course_id:
            return Response(
                {"error": "course_id обязателен"}, status=status.HTTP_400_BAD_REQUEST
            )

        course = get_object_or_404(Course, id=course_id)
        subscription = Subscription.objects.filter(user=user, course=course)

        if subscription.exists():
            subscription.delete()
            message = "Подписка удалена"
        else:
            Subscription.objects.create(user=user, course=course)
            message = "Подписка добавлена"

        return Response({"message": message}, status=status.HTTP_200_OK)

    pass
