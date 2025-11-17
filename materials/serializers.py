from rest_framework import serializers
from .models import Course, Lesson


class LessonSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Lesson.

    Обеспечивает преобразование объектов Lesson в JSON и обратно.
    Включает все поля модели.
    """

    class Meta:
        model = Lesson
        fields = "__all__"


class CourseSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Course.

    Обеспечивает преобразование объектов Course в JSON и обратно.
    Включает все поля модели, связанные уроки и количество уроков.

    Attributes:
        lessons (LessonSerializer): Список уроков, связанных с курсом (read-only)
        lessons_count (SerializerMethodField): Количество уроков в курсе (read-only)
    """

    lessons = LessonSerializer(many=True, read_only=True)
    lessons_count = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = ["id", "title", "preview", "description", "lessons_count", "lessons"]

    def get_lessons_count(self, obj):
        """
        Возвращает количество уроков в курсе.

        Args:
            obj (Course): Объект курса

        Returns:
            int: Количество уроков в курсе
        """
        return obj.lessons.count()
