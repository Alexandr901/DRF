from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    """
    Кастомный менеджер для модели User.

    Переопределяет стандартное поведение для работы с email вместо username.
    """

    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        """
        Создает и сохраняет пользователя с заданным email и паролем.

        Args:
            email (str): Email пользователя
            password (str): Пароль пользователя
            **extra_fields: Дополнительные поля пользователя

        Returns:
            User: Созданный объект пользователя

        Raises:
            ValueError: Если email не указан
        """
        if not email:
            raise ValueError("The given email must be set")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        """
        Создает обычного пользователя с заданным email и паролем.

        Args:
            email (str): Email пользователя
            password (str, optional): Пароль пользователя
            **extra_fields: Дополнительные поля пользователя

        Returns:
            User: Созданный объект пользователя
        """
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password, **extra_fields):
        """
        Создает суперпользователя с заданным email и паролем.

        Args:
            email (str): Email суперпользователя
            password (str): Пароль суперпользователя
            **extra_fields: Дополнительные поля пользователя

        Returns:
            User: Созданный объект суперпользователя

        Raises:
            ValueError: Если is_staff или is_superuser не установлены в True
        """
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self._create_user(email, password, **extra_fields)


class User(AbstractUser):
    """
    Кастомная модель пользователя с авторизацией по email.

    Attributes:
        email (EmailField): Уникальный email пользователя (используется для входа)
        phone (CharField): Номер телефона пользователя
        city (CharField): Город пользователя
        avatar (ImageField): Аватарка пользователя
    """

    username = None
    email = models.EmailField(unique=True, verbose_name="Email")
    phone = models.CharField(
        max_length=35, verbose_name="Телефон", blank=True, null=True
    )
    city = models.CharField(max_length=100, verbose_name="Город", blank=True, null=True)
    avatar = models.ImageField(
        upload_to="users/avatars/", verbose_name="Аватар", blank=True, null=True
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        """Строковое представление пользователя."""
        return self.email


class Payment(models.Model):
    """
    Модель платежа пользователя.

    Attributes:
        user (ForeignKey): Пользователь, совершивший платеж
        payment_date (DateTimeField): Дата и время оплаты
        paid_course (ForeignKey): Оплаченный курс (может быть null)
        paid_lesson (ForeignKey): Оплаченный урок (может быть null)
        amount (DecimalField): Сумма оплаты
        payment_method (CharField): Способ оплаты (наличные/перевод)
    """

    PAYMENT_METHOD_CASH = "cash"
    PAYMENT_METHOD_TRANSFER = "transfer"

    PAYMENT_METHOD_CHOICES = [
        (PAYMENT_METHOD_CASH, "Наличные"),
        (PAYMENT_METHOD_TRANSFER, "Перевод на счет"),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name="Пользователь",
        related_name="payments",
    )
    payment_date = models.DateTimeField(auto_now_add=True, verbose_name="Дата оплаты")
    paid_course = models.ForeignKey(
        "materials.Course",
        on_delete=models.SET_NULL,
        verbose_name="Оплаченный курс",
        null=True,
        blank=True,
        related_name="payments",
    )
    paid_lesson = models.ForeignKey(
        "materials.Lesson",
        on_delete=models.SET_NULL,
        verbose_name="Оплаченный урок",
        null=True,
        blank=True,
        related_name="payments",
    )
    amount = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="Сумма оплаты"
    )
    payment_method = models.CharField(
        max_length=20, choices=PAYMENT_METHOD_CHOICES, verbose_name="Способ оплаты"
    )

    stripe_product_id = models.CharField(
        max_length=255,
        verbose_name="ID продукта в Stripe",
        blank=True,
        null=True,
        help_text="Уникальный идентификатор продукта в системе Stripe",
    )
    stripe_price_id = models.CharField(
        max_length=255,
        verbose_name="ID цены в Stripe",
        blank=True,
        null=True,
        help_text="Уникальный идентификатор цены в системе Stripe",
    )
    stripe_session_id = models.CharField(
        max_length=255,
        verbose_name="ID сессии в Stripe",
        blank=True,
        null=True,
        help_text="Уникальный идентификатор сессии оплаты в системе Stripe",
    )
    stripe_payment_url = models.URLField(
        max_length=500,
        verbose_name="Ссылка на оплату Stripe",
        blank=True,
        null=True,
        help_text="URL для перенаправления пользователя на страницу оплаты Stripe",
    )
    stripe_payment_status = models.CharField(
        max_length=50,
        verbose_name="Статус оплаты в Stripe",
        blank=True,
        null=True,
        choices=[
            ("pending", "⏳ Ожидает оплаты"),
            ("paid", "✅ Оплачено"),
            ("failed", "❌ Ошибка оплаты"),
            ("canceled", "🚫 Отменено"),
            ("expired", "⏰ Время истекло"),
        ],
        default="pending",
        help_text="Текущий статус платежа в системе Stripe",
    )

    class Meta:
        verbose_name = "Платеж"
        verbose_name_plural = "Платежи"
        ordering = ["-payment_date"]

    def __str__(self):
        base_str = f"Платеж {self.user.email} - {self.amount} руб."
        if self.stripe_payment_status:
            return f"{base_str} [{self.get_stripe_payment_status_display()}]"
        return base_str

    def clean(self):
        """
        Проверяет, что указан либо курс, либо урок.
        """
        from django.core.exceptions import ValidationError

        if not self.paid_course and not self.paid_lesson:
            raise ValidationError("Необходимо указать либо курс, либо урок.")
        if self.paid_course and self.paid_lesson:
            raise ValidationError("Нельзя указать одновременно и курс, и урок.")
