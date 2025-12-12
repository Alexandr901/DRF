"""
Кастомная команда для ожидания базы данных.
"""

import time
from django.core.management.base import BaseCommand
from django.db import connections
from django.db.utils import OperationalError


class Command(BaseCommand):
    """
    Команда для ожидания готовности базы данных.
    """

    help = "Ожидает готовность базы данных"

    def handle(self, *args, **options):
        """
        Основной метод выполнения команды.
        """
        self.stdout.write("Ожидание базы данных...")
        db_conn = None
        max_retries = 30
        retry_delay = 1

        for i in range(max_retries):
            try:
                db_conn = connections["default"]
                db_conn.cursor()
                self.stdout.write(
                    self.style.SUCCESS(
                        f"✅ База данных доступна (попытка {i + 1}/{max_retries})"
                    )
                )
                return
            except OperationalError as e:
                if i == 0:
                    self.stdout.write(f"❌ Ошибка подключения: {e}")
                self.stdout.write(f"🕐 Повторная попытка через {retry_delay} секунд...")
                time.sleep(retry_delay)

        self.stdout.write(
            self.style.ERROR(
                "❌ Не удалось подключиться к базе данных после всех попыток"
            )
        )
        exit(1)
