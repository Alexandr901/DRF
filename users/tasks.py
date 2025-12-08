"""
Задачи Celery для приложения users.
"""

import logging
from celery import shared_task
from django.utils import timezone
from django.conf import settings
from datetime import timedelta
from .models import User

logger = logging.getLogger(__name__)


@shared_task
def check_inactive_users():
    """
    Проверяет пользователей по дате последнего входа и блокирует неактивных.

    Блокирует пользователей, которые не заходили более месяца.
    """
    try:
        # Вычисляем дату месяц назад
        one_month_ago = timezone.now() - timedelta(days=30)

        # Находим активных пользователей, которые не заходили более месяца
        inactive_users = User.objects.filter(
            is_active=True,
            last_login__lt=one_month_ago
        ).exclude(
            is_staff=True  # Не блокируем сотрудников
        ).exclude(
            is_superuser=True  # Не блокируем суперпользователей
        )

        blocked_count = 0
        notified_count = 0

        for user in inactive_users:
            try:
                # Блокируем пользователя
                user.is_active = False
                user.save(update_fields=['is_active'])
                blocked_count += 1

                logger.info(f"Пользователь {user.email} заблокирован за неактивность")

                # Можно также отправить уведомление
                send_user_blocked_notification.delay(user.id)
                notified_count += 1

            except Exception as e:
                logger.error(f"Ошибка при блокировке пользователя {user.email}: {e}")
                continue

        logger.info(f"Заблокировано {blocked_count} неактивных пользователей")

        return {
            'blocked_count': blocked_count,
            'notified_count': notified_count,
            'total_checked': inactive_users.count(),
        }

    except Exception as e:
        logger.error(f"Ошибка при проверке неактивных пользователей: {e}")
        return {
            'error': str(e),
            'blocked_count': 0,
            'notified_count': 0,
        }


@shared_task
def send_user_blocked_notification(user_id):
    """
    Отправляет уведомление пользователю о блокировке аккаунта.

    Args:
        user_id (int): ID пользователя
    """
    try:
        user = User.objects.get(id=user_id)

        # Подготавливаем контекст для письма
        context = {
            'user': user,
            'block_date': timezone.now().date(),
            'site_url': settings.SITE_URL or 'http://localhost:8000',
            'support_email': settings.SUPPORT_EMAIL or 'support@example.com',
        }

        # Рендерим письмо
        from django.template.loader import render_to_string
        from django.core.mail import send_mail

        html_message = render_to_string(
            'emails/account_blocked.html',
            context
        )
        text_message = render_to_string(
            'emails/account_blocked.txt',
            context
        )

        # Отправляем письмо
        send_mail(
            subject='Ваш аккаунт был заблокирован',
            message=text_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=True,
        )

        logger.info(f"Отправлено уведомление о блокировке пользователю {user.email}")
        return True

    except User.DoesNotExist:
        logger.error(f"Пользователь с ID {user_id} не найден")
        return False
    except Exception as e:
        logger.error(f"Ошибка отправки уведомления о блокировке: {e}")
        return False


@shared_task
def send_warning_email_before_block(days_before=7):
    """
    Отправляет предупреждающее письмо пользователям, которые скоро будут заблокированы.

    Args:
        days_before (int): За сколько дней до блокировки отправлять предупреждение
    """
    try:
        warning_date = timezone.now() - timedelta(days=30 - days_before)

        # Находим пользователей, которые скоро будут заблокированы
        users_to_warn = User.objects.filter(
            is_active=True,
            last_login__lt=warning_date,
            last_login__gt=timezone.now() - timedelta(days=30)
        ).exclude(
            is_staff=True
        ).exclude(
            is_superuser=True
        )

        warned_count = 0

        for user in users_to_warn:
            try:
                days_inactive = (timezone.now() - user.last_login).days
                days_left = 30 - days_inactive

                context = {
                    'user': user,
                    'days_inactive': days_inactive,
                    'days_left': days_left,
                    'site_url': settings.SITE_URL or 'http://localhost:8000',
                }

                from django.template.loader import render_to_string
                from django.core.mail import send_mail

                html_message = render_to_string(
                    'emails/warning_before_block.html',
                    context
                )
                text_message = render_to_string(
                    'emails/warning_before_block.txt',
                    context
                )

                send_mail(
                    subject=f'Внимание! Ваш аккаунт будет заблокирован через {days_left} дней',
                    message=text_message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    html_message=html_message,
                    fail_silently=True,
                )

                warned_count += 1
                logger.info(f"Отправлено предупреждение пользователю {user.email}")

            except Exception as e:
                logger.error(f"Ошибка отправки предупреждения пользователю {user.email}: {e}")
                continue

        logger.info(f"Отправлено {warned_count} предупреждающих писем")
        return warned_count

    except Exception as e:
        logger.error(f"Ошибка отправки предупреждающих писем: {e}")
        return 0
