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
        fields = '__all__'


class CourseSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Course.

    Обеспечивает преобразование объектов Course в JSON и обратно.
    Включает все поля модели и связанные уроки.

    Attributes:
        lessons (LessonSerializer): Список уроков, связанных с курсом (read-only)
    """

    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = '__all__'
