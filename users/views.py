from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter
from .models import Payment
from .serializers import PaymentSerializer
from .filters import PaymentFilter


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
    ordering_fields = ['payment_date']
    ordering = ['-payment_date']
