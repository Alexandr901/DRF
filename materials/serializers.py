from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from .models import Course, Lesson, Subscription
from .validators import validate_youtube_url, YouTubeValidator


class LessonSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Lesson.

    Обеспечивает преобразование объектов Lesson в JSON и обратно.
    Включает все поля модели и валидацию ссылки на видео.
    """

    # Используем функцию-валидатор для поля video_link
    video_link = serializers.URLField(
        validators=[validate_youtube_url],
        required=False,
        allow_blank=True,
        allow_null=True,
    )

    class Meta:
        model = Lesson
        fields = "__all__"

        # Дополнительно используем класс-валидатор для комплексной проверки
        validators = [
            YouTubeValidator(field="video_link"),
        ]

    def validate_video_link(self, value):
        """
        Дополнительная валидация поля video_link.

        Args:
            value (str): Значение поля video_link

        Returns:
            str: Валидированное значение

        Raises:
            serializers.ValidationError: Если значение не прошло валидацию
        """
        if value:
            try:
                validate_youtube_url(value)
            except ValidationError as e:
                raise serializers.ValidationError(e.message)
        return value


class CourseSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Course.
    """

    lessons = LessonSerializer(many=True, read_only=True)
    lessons_count = serializers.SerializerMethodField()
    is_subscribed = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = [
            "id",
            "title",
            "preview",
            "description",
            "lessons_count",
            "lessons",
            "owner",
            "is_subscribed",
        ]

    def get_lessons_count(self, obj):
        return obj.lessons.count()

    def get_is_subscribed(self, obj):
        """
        Проверяет, подписан ли текущий пользователь на этот курс.

        Returns:
            bool: True если пользователь подписан, иначе False
        """
        user = self.context["request"].user
        if user.is_authenticated:
            return Subscription.objects.filter(user=user, course=obj).exists()
        return False
