from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter
from .models import User, Payment
from .serializers import UserSerializer, UserRegisterSerializer, PaymentSerializer
from .filters import PaymentFilter
from .permissions import IsModerator, IsOwner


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


class PaymentViewSet(viewsets.ModelViewSet):
    """
    ViewSet для операций CRUD с моделью Payment.

    Обеспечивает следующие действия:
    - list: Получение списка платежей с фильтрацией и сортировкой
    - create: Создание нового платежа
    - retrieve: Получение конкретного платежа
    - update: Полное обновление платежа
    - partial_update: Частичное обновление платежа
    - destroy: Удаление платежа

    Поддерживает фильтрацию по:
    - курсу (paid_course)
    - уроку (paid_lesson)
    - способу оплаты (payment_method)

    Поддерживает сортировку по:
    - дате оплаты (payment_date, -payment_date)

    Attributes:
        queryset (QuerySet): Набор всех объектов Payment
        serializer_class (PaymentSerializer): Сериализатор для преобразования данных
        filter_backends: Бэкенды для фильтрации и сортировки
        filterset_class (PaymentFilter): Класс для фильтрации
    """

    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = PaymentFilter
    ordering_fields = ["payment_date"]
    ordering = ["-payment_date"]  # Сортировка по умолчанию - новые сначала

    def get_permissions(self):
        """
        Возвращает соответствующие права доступа в зависимости от действия.

        Returns:
            list: Список классов разрешений
        """
        if self.action in ["list", "retrieve"]:
            # Просмотр доступен владельцу или модератору
            self.permission_classes = [IsAuthenticated, IsOwner | IsModerator]
        else:
            # Создание, изменение, удаление - только модераторам
            self.permission_classes = [IsAuthenticated, IsModerator]
        return [permission() for permission in self.permission_classes]

    def get_queryset(self):
        """
        Возвращает queryset в зависимости от прав пользователя.

        Returns:
            QuerySet: Отфильтрованный набор платежей
        """
        queryset = super().get_queryset()
        if not self.request.user.groups.filter(name="moderators").exists():
            # Не-модераторы видят только свои платежи
            queryset = queryset.filter(user=self.request.user)
        return queryset
