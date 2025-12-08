"""
Настройка Celery для проекта LMS.
"""

import os
from celery import Celery
from celery.schedules import crontab

# Устанавливаем переменную окружения для настроек Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

# Создаем экземпляр Celery
app = Celery('lms_project')

# Загружаем конфигурацию из настроек Django с префиксом CELERY
app.config_from_object('django.conf:settings', namespace='CELERY')

# Автоматически обнаруживаем задачи во всех установленных приложениях
app.autodiscover_tasks()

# Настройка периодических задач для Celery Beat
app.conf.beat_schedule = {
    'check-inactive-users-every-day': {
        'task': 'users.tasks.check_inactive_users',
        'schedule': crontab(hour=3, minute=0),  # Ежедневно в 3:00
        'args': (),
    },
    'send-daily-stats': {
        'task': 'materials.tasks.send_daily_course_stats',
        'schedule': crontab(hour=9, minute=0),  # Ежедневно в 9:00
        'args': (),
    },
}

# Настройка Celery
app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='Europe/Moscow',
    enable_utc=True,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    task_track_started=True,
    worker_max_tasks_per_child=1000,
)

@app.task(bind=True)
def debug_task(self):
    """
    Тестовая задача для проверки работы Celery.
    """
    print(f'Request: {self.request!r}')
    return 'Celery работает!'


# Настройка периодических задач для Celery Beat
app.conf.beat_schedule = {
    'check-inactive-users-every-day': {
        'task': 'users.tasks.check_inactive_users',
        'schedule': crontab(hour=3, minute=0),  # Ежедневно в 3:00
        'args': (),
    },
    'send-warning-emails-weekly': {
        'task': 'users.tasks.send_warning_email_before_block',
        'schedule': crontab(hour=10, minute=0, day_of_week='monday'),  # Каждый понедельник в 10:00
        'args': (7,),  # За 7 дней до блокировки
    },
    'send-daily-stats': {
        'task': 'materials.tasks.send_daily_course_stats',
        'schedule': crontab(hour=9, minute=0),  # Ежедневно в 9:00
        'args': (),
    },
    'test-task-every-5-minutes': {
        'task': 'lms_project.celery.debug_task',
        'schedule': crontab(minute='*/5'),  # Каждые 5 минут (для тестирования)
        'args': (),
    },
}
