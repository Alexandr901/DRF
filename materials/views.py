from rest_framework import viewsets, generics
from .models import Course, Lesson
from .serializers import CourseSerializer, LessonSerializer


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
