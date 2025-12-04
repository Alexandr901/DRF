from jsonschema.exceptions import ValidationError
from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter
from .models import User, Payment
from .serializers import (
    UserSerializer,
    UserRegisterSerializer,
    PaymentSerializer,
    PaymentCreateSerializer,
)
from .filters import PaymentFilter
from .permissions import IsModerator, IsOwner
from drf_spectacular.utils import (
    extend_schema,
    extend_schema_view,
    OpenApiParameter,
    OpenApiTypes,
    OpenApiExample,
)


@extend_schema_view(
    list=extend_schema(
        summary="👥 Получить список пользователей",
        description="""
        Возвращает список всех пользователей в системе.

        **Права доступа:** Только модераторы
        """,
        parameters=[
            OpenApiParameter(
                name="search",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description="Поиск по email, имени или фамилии",
            ),
        ],
    ),
    retrieve=extend_schema(
        summary="👤 Получить пользователя по ID",
        description="Возвращает информацию о конкретном пользователе",
    ),
    create=extend_schema(
        summary="💳 Создать платеж",
        description="""
            Создает новый платеж в системе.

            **Права доступа:** Только модераторы

            **Интеграция с Stripe:**
            - Для способа оплаты 'transfer' автоматически создается сессия оплаты в Stripe
            - Генерируется ссылка для оплаты
            - Создается продукт и цена в Stripe

            **Примеры запросов:**
            """,
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "course_id": {
                        "type": "integer",
                        "description": "ID курса для оплаты",
                    },
                    "lesson_id": {
                        "type": "integer",
                        "description": "ID урока для оплаты",
                    },
                    "amount": {"type": "number", "description": "Сумма оплаты"},
                    "payment_method": {
                        "type": "string",
                        "enum": ["cash", "transfer"],
                        "description": "Способ оплаты",
                    },
                },
                "required": ["amount", "payment_method"],
            }
        },
        examples=[
            OpenApiExample(
                "Оплата курса через Stripe",
                value={
                    "course_id": 1,
                    "amount": 15000.00,
                    "payment_method": "transfer",
                },
                request_only=True,
            ),
            OpenApiExample(
                "Оплата урока наличными",
                value={"lesson_id": 1, "amount": 2000.00, "payment_method": "cash"},
                request_only=True,
            ),
        ],
    ),
)
class UserViewSet(viewsets.ModelViewSet):
    """
    ViewSet для операций CRUD с моделью User.

    Обеспечивает следующие действия:
    - list: Получение списка пользователей (только для модераторов)
    - retrieve: Получение информации о пользователе
    - create: Создание пользователя (регистрация)
    - update: Обновление пользователя
    - partial_update: Частичное обновление пользователя
    - destroy: Удаление пользователя

    Attributes:
        queryset (QuerySet): Набор всех объектов User
        serializer_class (UserSerializer): Сериализатор для преобразования данных
    """

    queryset = User.objects.all()

    def get_serializer_class(self):
        """
        Возвращает соответствующий сериализатор в зависимости от действия.

        Returns:
            Serializer: Класс сериализатора
        """
        if self.action == "create":
            return UserRegisterSerializer
        return UserSerializer

    def get_permissions(self):
        """
        Возвращает соответствующие права доступа в зависимости от действия.

        Returns:
            list: Список классов разрешений
        """
        if self.action == "create":
            # Регистрация доступна всем
            self.permission_classes = [AllowAny]
        elif self.action == "list":
            # Список пользователей доступен только модераторам
            self.permission_classes = [IsAuthenticated, IsModerator]
        else:
            # Остальные действия доступны владельцу или модератору
            self.permission_classes = [IsAuthenticated, IsOwner | IsModerator]
        return [permission() for permission in self.permission_classes]

    @action(detail=False, methods=["get"], permission_classes=[IsAuthenticated])
    def profile(self, request):
        """
        Возвращает профиль текущего пользователя.

        Args:
            request (Request): Объект запроса

        Returns:
            Response: Данные пользователя
        """
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)

    pass


@extend_schema_view(
    list=extend_schema(
        summary="💳 Получить список платежей",
        description="""
        Возвращает список платежей с фильтрацией и сортировкой.

        **Права доступа:** 
        - Обычные пользователи видят только свои платежи
        - Модераторы видят все платежи

        **Фильтрация:**
        - По курсу (paid_course)
        - По уроку (paid_lesson)
        - По способу оплаты (payment_method)

        **Сортировка:**
        - По дате оплаты (payment_date, -payment_date)
        """,
        parameters=[
            OpenApiParameter(
                name="paid_course",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description="Фильтр по ID курса",
            ),
            OpenApiParameter(
                name="paid_lesson",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description="Фильтр по ID урока",
            ),
            OpenApiParameter(
                name="payment_method",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description="Фильтр по способу оплаты",
                enum=["cash", "transfer"],
            ),
            OpenApiParameter(
                name="ordering",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description="Сортировка",
                enum=["payment_date", "-payment_date"],
            ),
        ],
    ),
    create=extend_schema(
        summary="💳 Создать платеж",
        description="""
        Создает новый платеж в системе.

        **Права доступа:** Только модераторы

        **Интеграция с Stripe:**
        - Для способа оплаты 'transfer' автоматически создается сессия оплаты в Stripe
        - Генерируется ссылка для оплаты
        - Создается продукт и цена в Stripe
        """,
    ),
    retrieve=extend_schema(
        summary="💳 Получить платеж по ID",
        description="Возвращает детальную информацию о платеже",
    ),
)
class PaymentViewSet(viewsets.ModelViewSet):
    class PaymentViewSet(viewsets.ModelViewSet):
        queryset = Payment.objects.all()

    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = PaymentFilter
    ordering_fields = ["payment_date"]
    ordering = ["-payment_date"]

    def get_serializer_class(self):
        """
        Возвращает соответствующий сериализатор в зависимости от действия.
        """
        if self.action == "create":
            return PaymentCreateSerializer
        return PaymentSerializer

    def get_permissions(self):
        """
        Возвращает соответствующие права доступа в зависимости от действия.
        """
        if self.action in ["list", "retrieve"]:
            self.permission_classes = [IsAuthenticated, IsOwner | IsModerator]
        else:
            self.permission_classes = [IsAuthenticated, IsModerator]
        return [permission() for permission in self.permission_classes]

    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.request.user.groups.filter(name="moderators").exists():
            queryset = queryset.filter(user=self.request.user)
        return queryset

    @extend_schema(
        summary="📊 Проверить статус оплаты",
        description="""
        Проверяет текущий статус оплаты в Stripe и обновляет его в системе.
        
        **Права доступа:** Владелец платежа или модератор
        """,
        responses={
            200: {
                "type": "object",
                "properties": {
                    "status": {
                        "type": "string",
                        "description": "Статус оплаты в Stripe",
                    },
                    "payment_url": {
                        "type": "string",
                        "description": "Ссылка для оплаты",
                    },
                    "amount": {"type": "number", "description": "Сумма оплаты"},
                    "currency": {"type": "string", "description": "Валюта оплаты"},
                },
            },
            400: {"type": "object", "properties": {"error": {"type": "string"}}},
        },
    )
    @action(detail=True, methods=["get"])
    def status(self, request, pk=None):
        """
        Проверяет статус оплаты в Stripe.
        """
        from materials.services.stripe_service import StripeService

        payment = self.get_object()

        # Если платеж через Stripe, проверяем статус
        if payment.stripe_session_id:
            try:
                session = StripeService.retrieve_session(payment.stripe_session_id)

                # Обновляем статус платежа в нашей системе
                old_status = payment.stripe_payment_status
                payment.stripe_payment_status = session.payment_status
                payment.save()

                response_data = {
                    "status": session.payment_status,
                    "payment_url": payment.stripe_payment_url,
                    "amount": payment.amount,
                    "currency": "RUB",
                    "status_changed": old_status != session.payment_status,
                }

                return Response(response_data)

            except ValidationError as e:
                return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        # Если платеж не через Stripe, возвращаем текущий статус
        return Response(
            {
                "status": payment.stripe_payment_status or "not_available",
                "payment_url": payment.stripe_payment_url,
                "amount": payment.amount,
                "currency": "RUB",
            }
        )
