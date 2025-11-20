from rest_framework import serializers
from .models import Course, Lesson, Subscription
from .validators import validate_youtube_url, YouTubeValidator


class LessonSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Lesson.
    """

    video_link = serializers.URLField(
        validators=[validate_youtube_url],
        required=False,
        allow_blank=True
    )

    class Meta:
        model = Lesson
        fields = '__all__'


class CourseSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Course.
    """

    lessons = LessonSerializer(many=True, read_only=True)
    lessons_count = serializers.SerializerMethodField()
    is_subscribed = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = ['id', 'title', 'preview', 'description', 'lessons_count', 'lessons', 'owner', 'is_subscribed']

    def get_lessons_count(self, obj):
        return obj.lessons.count()

    def get_is_subscribed(self, obj):
        """
        Проверяет, подписан ли текущий пользователь на этот курс.

        Returns:
            bool: True если пользователь подписан, иначе False
        """
        user = self.context['request'].user
        if user.is_authenticated:
            return Subscription.objects.filter(user=user, course=obj).exists()
        return False
