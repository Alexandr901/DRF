"""
Конфигурация Celery для проекта LMS.
"""

import os
from celery import Celery

# Устанавливаем переменную окружения для настроек Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "lms_project.settings")

# Создаем экземпляр Celery
app = Celery("lms_project")

# Загружаем настройки из settings.py
app.config_from_object("django.conf:settings", namespace="CELERY")

# Автоматически обнаруживаем задачи в приложениях Django
app.autodiscover_tasks()


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    """
    Тестовая задача для отладки Celery.
    """
    print(f"Запрос: {self.request!r}")
