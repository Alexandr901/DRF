from rest_framework import viewsets, generics
from rest_framework.permissions import IsAuthenticated
from .models import Course, Lesson
from .serializers import CourseSerializer, LessonSerializer
from .permissions import CoursePermissions, LessonPermissions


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

    Права доступа:
    - Модераторы: могут просматривать и редактировать, но не создавать и удалять
    - Владельцы: полный доступ к своим курсам
    - Обычные пользователи: могут только просматривать

    Attributes:
        queryset (QuerySet): Набор всех объектов Course
        serializer_class (CourseSerializer): Сериализатор для преобразования данных
        permission_classes: Права доступа
    """

    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated, CoursePermissions]

    def perform_create(self, serializer):
        """
        Автоматически привязывает текущего пользователя как владельца курса.

        Args:
            serializer: Сериализатор курса
        """
        serializer.save(owner=self.request.user)

    def get_queryset(self):
        """
        Возвращает queryset в зависимости от прав пользователя.

        Returns:
            QuerySet: Отфильтрованный набор курсов
        """
        queryset = super().get_queryset()
        if not self.request.user.groups.filter(name="moderators").exists():
            # Не-модераторы видят все курсы (или можно ограничить только свои)
            # Для демонстрации показываем все, но в реальном проекте можно изменить
            pass
        return queryset


class LessonListCreateView(generics.ListCreateAPIView):
    """
    API view для получения списка уроков и создания нового урока.

    Поддерживает методы:
    - GET: Возвращает список всех уроков
    - POST: Создает новый урок

    Права доступа:
    - Модераторы: могут только просматривать
    - Обычные пользователи: могут создавать и просматривать свои уроки

    Attributes:
        queryset (QuerySet): Набор всех объектов Lesson
        serializer_class (LessonSerializer): Сериализатор для преобразования данных
        permission_classes: Права доступа
    """

    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, LessonPermissions]

    def perform_create(self, serializer):
        """
        Автоматически привязывает текущего пользователя как владельца урока.

        Args:
            serializer: Сериализатор урока
        """
        serializer.save(owner=self.request.user)


class LessonRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    """
    API view для операций с конкретным уроком.

    Поддерживает методы:
    - GET: Получение конкретного урока
    - PUT: Полное обновление урока
    - PATCH: Частичное обновление урока
    - DELETE: Удаление урока

    Права доступа:
    - Модераторы: могут просматривать и редактировать, но не удалять
    - Владельцы: полный доступ к своим урокам

    Attributes:
        queryset (QuerySet): Набор всех объектов Lesson
        serializer_class (LessonSerializer): Сериализатор для преобразования данных
        permission_classes: Права доступа
    """

    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, LessonPermissions]
