"""
Тесты для валидаторов приложения materials.
"""

from django.test import TestCase
from django.core.exceptions import ValidationError
from materials.validators import validate_youtube_url, YouTubeValidator


class ValidatorsTestCase(TestCase):
    """
    Тестовый случай для валидаторов.
    """

    def test_validate_youtube_url_valid(self):
        """
        Тест валидации корректной YouTube ссылки.
        """
        valid_urls = [
            "https://www.youtube.com/watch?v=test",
            "https://youtube.com/watch?v=test",
            "http://www.youtube.com/watch?v=test",
            "https://www.youtube.com/embed/test",
            "https://youtu.be/test",  # Короткие ссылки YouTube
            "http://youtu.be/test",
            "https://www.youtube.com/shorts/test",  # YouTube Shorts
            "https://youtube.com/shorts/test",
        ]

        for url in valid_urls:
            try:
                validate_youtube_url(url)
            except ValidationError:
                self.fail(
                    f"validate_youtube_url raised ValidationError for valid URL: {url}"
                )

    def test_validate_youtube_url_invalid(self):
        """
        Тест валидации некорректных ссылок.
        """
        invalid_urls = [
            "https://vimeo.com/test",
            "https://rutube.ru/test",
            "https://example.com/video",
            "https://dzen.ru/video/test",
            "https://vk.com/video/test",
        ]

        for url in invalid_urls:
            with self.assertRaises(ValidationError):
                validate_youtube_url(url)

    def test_youtube_validator_class(self):
        """
        Тест класса-валидатора YouTubeValidator.
        """
        validator = YouTubeValidator(field="video_link")

        # Valid data
        valid_data = [
            {"video_link": "https://www.youtube.com/watch?v=test"},
            {"video_link": "https://youtu.be/test"},
            {"video_link": "https://www.youtube.com/embed/test"},
        ]

        for data in valid_data:
            try:
                validator(data)
            except ValidationError:
                self.fail(
                    f"YouTubeValidator raised ValidationError for valid data: {data}"
                )

        # Invalid data
        invalid_data = [
            {"video_link": "https://vimeo.com/test"},
            {"video_link": "https://rutube.ru/test"},
        ]

        for data in invalid_data:
            with self.assertRaises(ValidationError):
                validator(data)

    def test_empty_url_validation(self):
        """
        Тест валидации пустой ссылки.
        """
        # Пустая ссылка должна проходить валидацию (если поле не обязательное)
        try:
            validate_youtube_url("")
            validate_youtube_url(None)
        except ValidationError:
            self.fail("validate_youtube_url raised ValidationError for empty URL")

    def test_youtube_validator_with_different_field_name(self):
        """
        Тест валидатора с другим именем поля.
        """
        validator = YouTubeValidator(field="video_url")

        valid_data = {"video_url": "https://www.youtube.com/watch?v=test"}
        try:
            validator(valid_data)
        except ValidationError:
            self.fail(
                "YouTubeValidator raised ValidationError for valid data with different field name"
            )

        invalid_data = {"video_url": "https://vimeo.com/test"}
        with self.assertRaises(ValidationError):
            validator(invalid_data)
