"""
Задачи Celery для приложения materials.
"""

import logging
from celery import shared_task
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from .models import Course, Subscription, Lesson
from users.models import User
from datetime import timedelta

logger = logging.getLogger(__name__)


@shared_task
def send_course_update_notification(course_id, updated_fields=None):
    """
    Отправляет уведомления об обновлении курса всем подписанным пользователям.

    Args:
        course_id (int): ID обновленного курса
        updated_fields (list): Список обновленных полей курса
    """
    try:
        course = Course.objects.get(id=course_id)

        # Получаем всех подписанных пользователей
        subscriptions = Subscription.objects.filter(course=course)

        if not subscriptions.exists():
            logger.info(f"На курс {course.title} нет подписчиков")
            return 0

        sent_count = 0

        for subscription in subscriptions:
            try:
                # Формируем контекст для письма
                context = {
                    'course': course,
                    'user': subscription.user,
                    'updated_fields': updated_fields or [],
                    'site_url': settings.SITE_URL or 'http://localhost:8000',
                }

                # Рендерим HTML и текстовую версии письма
                html_message = render_to_string(
                    'emails/course_updated.html',
                    context
                )
                text_message = render_to_string(
                    'emails/course_updated.txt',
                    context
                )

                # Отправляем письмо
                send_mail(
                    subject=f'Обновление курса: {course.title}',
                    message=text_message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[subscription.user.email],
                    html_message=html_message,
                    fail_silently=False,
                )

                sent_count += 1
                logger.info(f"Отправлено уведомление пользователю {subscription.user.email}")

            except Exception as e:
                logger.error(f"Ошибка отправки письма пользователю {subscription.user.email}: {e}")
                continue

        logger.info(f"Отправлено {sent_count} уведомлений об обновлении курса {course.title}")
        return sent_count

    except Course.DoesNotExist:
        logger.error(f"Курс с ID {course_id} не найден")
        return 0
    except Exception as e:
        logger.error(f"Ошибка при отправке уведомлений: {e}")
        return 0


@shared_task
def send_lesson_update_notification(lesson_id, updated_fields=None):
    """
    Отправляет уведомления об обновлении урока всем подписанным на курс пользователям.

    Args:
        lesson_id (int): ID обновленного урока
        updated_fields (list): Список обновленных полей урока
    """
    try:
        lesson = Lesson.objects.get(id=lesson_id)
        course = lesson.course

        # Проверяем, обновлялся ли курс в последние 4 часа
        four_hours_ago = timezone.now() - timedelta(hours=4)
        if course.updated_at and course.updated_at > four_hours_ago:
            logger.info(f"Курс {course.title} обновлялся недавно, уведомление не отправляется")
            return 0

        # Вызываем задачу отправки уведомления о курсе
        return send_course_update_notification.delay(course.id, updated_fields)

    except Lesson.DoesNotExist:
        logger.error(f"Урок с ID {lesson_id} не найден")
        return 0
    except Exception as e:
        logger.error(f"Ошибка при отправке уведомлений об уроке: {e}")
        return 0


@shared_task
def send_daily_course_stats():
    """
    Отправляет ежедневную статистику по курсам (периодическая задача).
    """
    try:
        # Получаем все активные курсы
        courses = Course.objects.filter(is_active=True)

        # Формируем статистику
        stats = []
        for course in courses:
            lesson_count = course.lessons.count()
            subscription_count = course.subscriptions.count()
            stats.append({
                'title': course.title,
                'lesson_count': lesson_count,
                'subscription_count': subscription_count,
            })

        # Отправляем статистику администраторам
        admins = User.objects.filter(is_staff=True)

        for admin in admins:
            context = {
                'admin': admin,
                'stats': stats,
                'total_courses': courses.count(),
                'date': timezone.now().date(),
            }

            html_message = render_to_string(
                'emails/daily_stats.html',
                context
            )
            text_message = render_to_string(
                'emails/daily_stats.txt',
                context
            )

            send_mail(
                subject=f'Ежедневная статистика курсов - {timezone.now().date()}',
                message=text_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[admin.email],
                html_message=html_message,
                fail_silently=True,
            )

        logger.info(f"Отправлена ежедневная статистика {len(admins)} администраторам")
        return len(admins)

    except Exception as e:
        logger.error(f"Ошибка при отправке ежедневной статистики: {e}")
        return 0
