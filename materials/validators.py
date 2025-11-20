"""
Валидаторы для приложения materials.
"""

from django.core.exceptions import ValidationError
from urllib.parse import urlparse


def validate_youtube_url(value):
    """
    Валидатор для проверки, что ссылка ведет на youtube.com.

    Args:
        value (str): URL для проверки

    Raises:
        ValidationError: Если ссылка не ведет на youtube.com
    """
    if value:
        parsed_url = urlparse(value)
        # Проверяем, что домен - youtube.com
        if 'youtube.com' not in parsed_url.netloc:
            raise ValidationError('Разрешены только ссылки на youtube.com')


class YouTubeValidator:
    """
    Валидатор класса для проверки YouTube ссылок.

    Может быть использован в сериализаторах через validators.
    """

    def __init__(self, field='video_link'):
        self.field = field

    def __call__(self, attrs):
        """
        Проверяет, что ссылка ведет на YouTube.

        Args:
            attrs (dict): Атрибуты для валидации

        Raises:
            ValidationError: Если ссылка не ведет на YouTube
        """
        video_link = attrs.get(self.field)
        if video_link:
            parsed_url = urlparse(video_link)
            if 'youtube.com' not in parsed_url.netloc:
                raise ValidationError({
                    self.field: 'Разрешены только ссылки на youtube.com'
                })
