"""
Задачи Celery для приложения users.
"""

from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.conf import settings

User = get_user_model()


@shared_task
def check_inactive_users(days_inactive=30):
    """
    Блокирует пользователей, которые не заходили более указанного количества дней.
    Отправляет уведомление перед блокировкой.

    Args:
        days_inactive (int): Количество дней неактивности для блокировки

    Returns:
        str: Результат выполнения задачи
    """
    cutoff_date = timezone.now() - timedelta(days=days_inactive)
    inactive_users = User.objects.filter(
        last_login__lt=cutoff_date,
        is_active=True
    )

    count = 0
    for user in inactive_users:
        # Отправляем уведомление пользователю
        try:
            subject = 'Ваш аккаунт будет заблокирован за неактивность'
            message = f'''
            Здравствуйте, {user.first_name or 'пользователь'}!

            Ваш аккаунт {user.email} будет заблокирован через 7 дней 
            из-за длительного отсутствия активности на платформе.

            Для предотвращения блокировки просто войдите в систему.

            С уважением,
            Команда LMS
            '''
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=True
            )
        except Exception as e:
            print(f"Ошибка отправки уведомления для {user.email}: {str(e)}")

        count += 1

    # Блокируем крайне неактивных пользователей (более 60 дней)
    extreme_cutoff_date = timezone.now() - timedelta(days=days_inactive + 30)
    extreme_inactive_users = User.objects.filter(
        last_login__lt=extreme_cutoff_date,
        is_active=True
    )

    extreme_count = extreme_inactive_users.update(is_active=False)

    return f'''
    ✅ Проверка неактивных пользователей завершена:
       - Отправлено предупреждений: {count}
       - Заблокировано пользователей: {extreme_count}
    '''
