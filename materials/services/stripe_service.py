"""
Сервис для работы с Stripe API.
"""

import stripe
from django.conf import settings
from django.core.exceptions import ValidationError

# Настройка Stripe с нашим секретным ключом
stripe.api_key = settings.STRIPE_API_KEY


class StripeService:
    """
    Сервис для взаимодействия с Stripe API.

    Предоставляет методы для:
    - Создания продуктов
    - Создания цен
    - Создания сессий оплаты
    - Получения информации о сессиях
    """

    @staticmethod
    def create_product(name: str, description: str = None) -> dict:
        """
        Создает продукт в Stripe.

        Args:
            name (str): Название продукта
            description (str, optional): Описание продукта

        Returns:
            dict: Данные созданного продукта из Stripe

        Raises:
            ValidationError: Если произошла ошибка при создании продукта

        Example:
            >>> product = StripeService.create_product("Курс Python", "Описание курса")
            >>> print(product.id)  # prod_ABC123...
        """
        try:
            product_data = {"name": name, "metadata": {"service": "lms"}}

            if description:
                product_data["description"] = description

            product = stripe.Product.create(**product_data)
            return product

        except stripe.error.StripeError as e:
            error_message = f"Ошибка создания продукта в Stripe: {str(e)}"
            raise ValidationError(error_message)

    @staticmethod
    def create_price(product_id: str, amount: int, currency: str = "usd") -> dict:
        """
        Создает цену для продукта в Stripe.

        Args:
            product_id (str): ID продукта в Stripe
            amount (int): Сумма в минимальных единицах валюты (копейки/центы)
            currency (str): Валюта (по умолчанию 'usd')

        Returns:
            dict: Данные созданной цены из Stripe

        Raises:
            ValidationError: Если произошла ошибка при создании цены

        Example:
            >>> price = StripeService.create_price("prod_ABC123", 1500000)  # 15000.00 RUB
        """
        try:
            price = stripe.Price.create(
                product=product_id,
                unit_amount=amount,  # Сумма в копейках/центах
                currency=currency,
                metadata={"service": "lms"},
            )
            return price

        except stripe.error.StripeError as e:
            error_message = f"Ошибка создания цены в Stripe: {str(e)}"
            raise ValidationError(error_message)

    @staticmethod
    def create_checkout_session(
        price_id: str,
        success_url: str = None,
        cancel_url: str = None,
        metadata: dict = None,
    ) -> dict:
        """
        Создает сессию checkout в Stripe.

        Args:
            price_id (str): ID цены в Stripe
            success_url (str): URL для перенаправления после успешной оплаты
            cancel_url (str): URL для перенаправления при отмене оплаты
            metadata (dict): Дополнительные метаданные

        Returns:
            dict: Данные созданной сессии из Stripe

        Raises:
            ValidationError: Если произошла ошибка при создании сессии

        Example:
            >>> session = StripeService.create_checkout_session("price_ABC123")
            >>> print(session.url)  # Ссылка для оплаты
        """
        try:
            if not success_url:
                success_url = settings.FRONTEND_SUCCESS_URL
            if not cancel_url:
                cancel_url = settings.FRONTEND_CANCEL_URL

            session_data = {
                "line_items": [
                    {
                        "price": price_id,
                        "quantity": 1,
                    }
                ],
                "mode": "payment",
                "success_url": success_url,
                "cancel_url": cancel_url,
                "metadata": {"service": "lms"},
            }

            # Добавляем пользовательские метаданные если они есть
            if metadata:
                session_data["metadata"].update(metadata)

            session = stripe.checkout.Session.create(**session_data)
            return session

        except stripe.error.StripeError as e:
            error_message = f"Ошибка создания сессии оплаты в Stripe: {str(e)}"
            raise ValidationError(error_message)

    @staticmethod
    def retrieve_session(session_id: str) -> dict:
        """
        Получает информацию о сессии оплаты.

        Args:
            session_id (str): ID сессии в Stripe

        Returns:
            dict: Данные сессии из Stripe

        Raises:
            ValidationError: Если произошла ошибка при получении сессии
        """
        try:
            session = stripe.checkout.Session.retrieve(session_id)
            return session

        except stripe.error.StripeError as e:
            error_message = f"Ошибка получения сессии из Stripe: {str(e)}"
            raise ValidationError(error_message)

    @staticmethod
    def convert_amount_to_cents(amount: float) -> int:
        """
        Конвертирует сумму в копейки/центы для Stripe.

        Args:
            amount (float): Сумма в основной валюте (рубли/доллары)

        Returns:
            int: Сумма в минимальных единицах валюты

        Example:
            >>> StripeService.convert_amount_to_cents(15000.00)  # 1500000
        """
        return int(amount * 100)
