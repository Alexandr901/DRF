from rest_framework import viewsets, generics
from django.http import HttpResponse
from .models import Course, Lesson
from .serializers import CourseSerializer, LessonSerializer


def home(request):
    """
    Домашняя страница API.

    Отображает информацию о доступных эндпоинтах и ссылки для навигации.

    Args:
        request (HttpRequest): Объект запроса

    Returns:
        HttpResponse: HTML-страница с информацией об API
    """
    html = """
    <html>
        <head>
            <title>LMS API</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                .container { max-width: 800px; margin: 0 auto; }
                .endpoint { background: #f5f5f5; padding: 10px; margin: 10px 0; border-left: 4px solid #007cba; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🚀 LMS API Server</h1>
                <p>Добро пожаловать в систему управления обучением (LMS)</p>

                <h2>📚 Доступные эндпоинты:</h2>

                <div class="endpoint">
                    <strong>GET/POST</strong> <code>/api/courses/</code> - Список курсов и создание нового
                </div>

                <div class="endpoint">
                    <strong>GET/PUT/DELETE</strong> <code>/api/courses/1/</code> - Получение, обновление, удаление курса
                </div>

                <div class="endpoint">
                    <strong>GET/POST</strong> <code>/api/lessons/</code> - Список уроков и создание нового
                </div>

                <div class="endpoint">
                    <strong>GET/PUT/DELETE</strong> <code>/api/lessons/1/</code> - Получение, обновление, удаление урока
                </div>

                <h2>🔗 Полезные ссылки:</h2>
                <ul>
                    <li><a href="/api/">API Root</a></li>
                    <li><a href="/admin/">Админ панель</a></li>
                    <li><a href="/api/courses/">Список курсов</a></li>
                    <li><a href="/api/lessons/">Список уроков</a></li>
                </ul>
            </div>
        </body>
    </html>
    """
    return HttpResponse(html)


class CourseViewSet(viewsets.ModelViewSet):
    """
    ViewSet для операций CRUD с моделью Course.

    Обеспечивает следующие действия:
    - list: Получение списка всех курсов
    - create: Создание нового курса
    - retrieve: Получение конкретного курса
    - update: Полное обновление курса
    - partial_update: Частичное обновление курса
    - destroy: Удаление курса

    Attributes:
        queryset (QuerySet): Набор всех объектов Course
        serializer_class (CourseSerializer): Сериализатор для преобразования данных
    """

    queryset = Course.objects.all()
    serializer_class = CourseSerializer


class LessonListCreateView(generics.ListCreateAPIView):
    """
    API view для получения списка уроков и создания нового урока.

    Поддерживает методы:
    - GET: Возвращает список всех уроков
    - POST: Создает новый урок

    Attributes:
        queryset (QuerySet): Набор всех объектов Lesson
        serializer_class (LessonSerializer): Сериализатор для преобразования данных
    """

    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer


class LessonRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    """
    API view для операций с конкретным уроком.

    Поддерживает методы:
    - GET: Получение конкретного урока
    - PUT: Полное обновление урока
    - PATCH: Частичное обновление урока
    - DELETE: Удаление урока

    Attributes:
        queryset (QuerySet): Набор всех объектов Lesson
        serializer_class (LessonSerializer): Сериализатор для преобразования данных
    """

    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
