from jsonschema.exceptions import ValidationError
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


class PaymentCreateSerializer(serializers.ModelSerializer):
    """
    Сериализатор для создания платежей с интеграцией Stripe.
    """

    course_id = serializers.IntegerField(write_only=True, required=False)
    lesson_id = serializers.IntegerField(write_only=True, required=False)

    class Meta:
        model = Payment
        fields = [
            "course_id",
            "lesson_id",
            "amount",
            "payment_method",
            "stripe_payment_url",
            "stripe_payment_status",
        ]
        read_only_fields = ["stripe_payment_url", "stripe_payment_status"]

    def validate(self, attrs):
        """
        Проверяет корректность данных перед созданием платежа.
        """
        course_id = attrs.get("course_id")
        lesson_id = attrs.get("lesson_id")
        amount = attrs.get("amount")
        payment_method = attrs.get("payment_method")

        # Проверяем, что указан либо курс, либо урок
        if not course_id and not lesson_id:
            raise serializers.ValidationError(
                {"error": "Необходимо указать либо курс, либо урок."}
            )

        if course_id and lesson_id:
            raise serializers.ValidationError(
                {"error": "Нельзя указать одновременно и курс, и урок."}
            )

        # Проверяем сумму оплаты
        if amount is None or amount <= 0:
            raise serializers.ValidationError(
                {"amount": "Сумма оплаты должна быть положительным числом."}
            )

        # Для Stripe проверяем минимальную сумму
        if payment_method == Payment.PAYMENT_METHOD_TRANSFER and amount < 1:
            raise serializers.ValidationError(
                {"amount": "Минимальная сумма для оплаты через Stripe - 1 рубль."}
            )

        return attrs

    def create(self, validated_data):
        """
        Создает платеж и настраивает оплату через Stripe при необходимости.
        """
        from materials.services.stripe_service import StripeService
        from materials.models import Course, Lesson

        user = self.context["request"].user
        course_id = validated_data.pop("course_id", None)
        lesson_id = validated_data.pop("lesson_id", None)
        amount = validated_data.get("amount")
        payment_method = validated_data.get("payment_method")

        # Получаем объекты курса или урока
        course = None
        lesson = None
        product_name = ""
        product_description = ""

        if course_id:
            try:
                course = Course.objects.get(id=course_id)
                product_name = f"Курс: {course.title}"
                product_description = course.description or "Без описания"
            except Course.DoesNotExist:
                raise serializers.ValidationError(
                    {"course_id": "Курс с указанным ID не существует."}
                )
        elif lesson_id:
            try:
                lesson = Lesson.objects.get(id=lesson_id)
                product_name = f"Урок: {lesson.title}"
                product_description = lesson.description or "Без описания"
            except Lesson.DoesNotExist:
                raise serializers.ValidationError(
                    {"lesson_id": "Урок с указанным ID не существует."}
                )

        # Создаем платеж в нашей системе
        payment = Payment.objects.create(
            user=user,
            paid_course=course,
            paid_lesson=lesson,
            amount=amount,
            payment_method=payment_method,
            stripe_payment_status="pending",
        )

        # Если способ оплаты - перевод, создаем сессию в Stripe
        if payment_method == Payment.PAYMENT_METHOD_TRANSFER:
            try:
                # Создаем продукт в Stripe
                product = StripeService.create_product(
                    product_name, product_description
                )
                payment.stripe_product_id = product.id

                # Конвертируем сумму в копейки и создаем цену в Stripe
                amount_in_cents = StripeService.convert_amount_to_cents(amount)
                price = StripeService.create_price(product.id, amount_in_cents, "rub")
                payment.stripe_price_id = price.id

                # Создаем сессию оплаты с метаданными
                metadata = {
                    "payment_id": str(payment.id),
                    "user_id": str(user.id),
                    "product_type": "course" if course else "lesson",
                    "product_id": str(course.id if course else lesson.id),
                }

                session = StripeService.create_checkout_session(
                    price.id, metadata=metadata
                )
                payment.stripe_session_id = session.id
                payment.stripe_payment_url = session.url

                payment.save()

                # Логируем успешное создание
                print(f"✅ Создан платеж {payment.id} с Stripe сессией {session.id}")

            except ValidationError as e:
                # Если произошла ошибка при создании в Stripe, удаляем платеж
                payment.delete()
                raise serializers.ValidationError({"stripe_error": str(e)})
            except Exception as e:
                # Ловим любые другие ошибки
                payment.delete()
                raise serializers.ValidationError(
                    {"error": f"Неизвестная ошибка при создании платежа: {str(e)}"}
                )

        return payment
