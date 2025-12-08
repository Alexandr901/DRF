from django.db import models
from django.conf import settings


class Course(models.Model):
    """
    Модель курса для системы обучения.

    Attributes:
        title (CharField): Название курса
        preview (ImageField): Превью изображение курса
        description (TextField): Описание курса
        owner (ForeignKey): Владелец курса
    """

    title = models.CharField(max_length=150, verbose_name="Название")
    preview = models.ImageField(
        upload_to="courses/previews/", verbose_name="Превью", blank=True, null=True
    )
    description = models.TextField(verbose_name="Описание", blank=True, null=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        verbose_name="Владелец",
        null=True,
        blank=True,
        related_name="courses",

    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата последнего обновления'
    )

    # Поле для отслеживания, был ли курс обновлен за последние 4 часа
    @property
    def was_recently_updated(self):
        """
        Проверяет, обновлялся ли курс в последние 4 часа.
        """
        from django.utils import timezone
        from datetime import timedelta

        if not self.updated_at:
            return False

        four_hours_ago = timezone.now() - timedelta(hours=4)
        return self.updated_at > four_hours_ago

    class Meta:
        verbose_name = 'Курс'
        verbose_name_plural = 'Курсы'
        ordering = ['-updated_at']  # Сортировка по дате обновления

    class Meta:
        verbose_name = "Курс"
        verbose_name_plural = "Курсы"

    def __str__(self):
        """Строковое представление курса."""
        return self.title


class Lesson(models.Model):
    """
    Модель урока, связанного с курсом.

    Attributes:
        title (CharField): Название урока
        description (TextField): Описание урока
        preview (ImageField): Превью изображение урока
        video_link (URLField): Ссылка на видео урока
        course (ForeignKey): Ссылка на родительский курс
        owner (ForeignKey): Владелец урока
    """

    title = models.CharField(max_length=150, verbose_name="Название")
    description = models.TextField(verbose_name="Описание", blank=True, null=True)
    preview = models.ImageField(
        upload_to="lessons/previews/", verbose_name="Превью", blank=True, null=True
    )
    video_link = models.URLField(verbose_name="Ссылка на видео", blank=True, null=True)
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, verbose_name="Курс", related_name="lessons"
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        verbose_name="Владелец",
        null=True,
        blank=True,
        related_name="lessons",
    )

    class Meta:
        verbose_name = "Урок"
        verbose_name_plural = "Уроки"

    def __str__(self):
        """Строковое представление урока."""
        return self.title


class Subscription(models.Model):
    """
    Модель подписки пользователя на курс.

    Attributes:
        user (ForeignKey): Пользователь, подписавшийся на курс
        course (ForeignKey): Курс, на который подписан пользователь
        subscribed_at (DateTimeField): Дата и время подписки
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name="Пользователь",
        related_name="subscriptions",
    )
    course = models.ForeignKey(
        "Course",
        on_delete=models.CASCADE,
        verbose_name="Курс",
        related_name="subscriptions",
    )
    subscribed_at = models.DateTimeField(
        auto_now_add=True, verbose_name="Дата подписки"
    )

    class Meta:
        verbose_name = "Подписка"
        verbose_name_plural = "Подписки"
        unique_together = ["user", "course"]  # Одна подписка на пользователя и курс

    def __str__(self):
        return f"{self.user.email} подписан на {self.course.title}"
