import django_filters
from .models import Payment


class PaymentFilter(django_filters.FilterSet):
    """
    Фильтр для модели Payment.

    Поддерживает:
    - Сортировку по дате оплаты
    - Фильтрацию по курсу
    - Фильтрацию по уроку
    - Фильтрацию по способу оплаты
    """

    # Фильтрация по курсу
    paid_course = django_filters.NumberFilter(field_name="paid_course__id")

    # Фильтрация по уроку
    paid_lesson = django_filters.NumberFilter(field_name="paid_lesson__id")

    # Фильтрация по способу оплаты
    payment_method = django_filters.ChoiceFilter(choices=Payment.PAYMENT_METHOD_CHOICES)

    # Сортировка
    ordering = django_filters.OrderingFilter(
        fields=(
            ("payment_date", "payment_date"),
            ("-payment_date", "payment_date_desc"),
        ),
        field_labels={
            "payment_date": "Дата оплаты (по возрастанию)",
            "-payment_date": "Дата оплаты (по убыванию)",
        },
    )

    class Meta:
        model = Payment
        fields = ["paid_course", "paid_lesson", "payment_method"]
