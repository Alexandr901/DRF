from rest_framework import serializers
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Payment.

    Обеспечивает преобразование объектов Payment в JSON и обратно.
    Включает все поля модели и дополнительные поля для удобства.
    """

    # Добавляем читаемые поля вместо ID
    user_email = serializers.CharField(source='user.email', read_only=True)
    course_title = serializers.CharField(source='paid_course.title', read_only=True)
    lesson_title = serializers.CharField(source='paid_lesson.title', read_only=True)

    class Meta:
        model = Payment
        fields = [
            'id', 'user', 'user_email', 'payment_date',
            'paid_course', 'course_title', 'paid_lesson', 'lesson_title',
            'amount', 'payment_method'
        ]
