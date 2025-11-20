from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User, Payment


class UserSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели User.

    Используется для отображения информации о пользователе.
    """

    class Meta:
        model = User
        fields = ["id", "email", "first_name", "last_name", "phone", "city", "avatar"]
        read_only_fields = ["id"]


class UserRegisterSerializer(serializers.ModelSerializer):
    """
    Сериализатор для регистрации новых пользователей.

    Включает проверку пароля и подтверждение пароля.
    """

    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            "email",
            "password",
            "password_confirm",
            "first_name",
            "last_name",
            "phone",
            "city",
        ]

    def validate(self, attrs):
        """
        Проверяет, что пароль и подтверждение пароля совпадают.

        Args:
            attrs (dict): Атрибуты для валидации

        Returns:
            dict: Валидированные атрибуты

        Raises:
            serializers.ValidationError: Если пароли не совпадают
        """
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password": "Пароли не совпадают."})
        return attrs

    def create(self, validated_data):
        """
        Создает нового пользователя.

        Args:
            validated_data (dict): Валидированные данные пользователя

        Returns:
            User: Созданный пользователь
        """
        validated_data.pop("password_confirm")
        user = User.objects.create_user(**validated_data)
        return user


class PaymentSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Payment.

    Обеспечивает преобразование объектов Payment в JSON и обратно.
    Включает все поля модели и дополнительные поля для удобства.
    """

    user_email = serializers.CharField(source="user.email", read_only=True)
    course_title = serializers.CharField(source="paid_course.title", read_only=True)
    lesson_title = serializers.CharField(source="paid_lesson.title", read_only=True)

    class Meta:
        model = Payment
        fields = [
            "id",
            "user",
            "user_email",
            "payment_date",
            "paid_course",
            "course_title",
            "paid_lesson",
            "lesson_title",
            "amount",
            "payment_method",
        ]
