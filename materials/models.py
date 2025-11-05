from django.db import models


class Course(models.Model):
    """
    Модель курса для системы обучения.

    Attributes:
        title (CharField): Название курса
        preview (ImageField): Превью изображение курса
        description (TextField): Описание курса
    """

    title = models.CharField(max_length=150, verbose_name='Название')
    preview = models.ImageField(upload_to='courses/previews/', verbose_name='Превью', blank=True, null=True)
    description = models.TextField(verbose_name='Описание', blank=True, null=True)

    class Meta:
        verbose_name = 'Курс'
        verbose_name_plural = 'Курсы'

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
    """

    title = models.CharField(max_length=150, verbose_name='Название')
    description = models.TextField(verbose_name='Описание', blank=True, null=True)
    preview = models.ImageField(upload_to='lessons/previews/', verbose_name='Превью', blank=True, null=True)
    video_link = models.URLField(verbose_name='Ссылка на видео', blank=True, null=True)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, verbose_name='Курс', related_name='lessons')

    class Meta:
        verbose_name = 'Урок'
        verbose_name_plural = 'Уроки'

    def __str__(self):
        """Строковое представление урока."""
        return self.title
