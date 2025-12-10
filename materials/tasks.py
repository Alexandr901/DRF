from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from .models import Course, Subscription


@shared_task
def send_course_update_notification(course_id, user_emails):
    """
    Отправляет уведомление об обновлении курса на email пользователей.

    Args:
        course_id (int): ID курса, который был обновлен
        user_emails (list): Список email подписанных пользователей
    """
    try:
        course = Course.objects.get(id=course_id)
        subject = f'Обновление курса: {course.title}'
        message = f'''
        Здравствуйте!

        Курс "{course.title}" был обновлен. Проверьте новые материалы!

        Описание курса: {course.description[:100]}...

        Ссылка на курс: http://localhost:8000/api/courses/{course_id}/

        С уважением,
        Команда LMS
        '''
        from_email = settings.DEFAULT_FROM_EMAIL

        # Отправляем письма каждому пользователю
        for email in user_emails:
            send_mail(subject, message, from_email, [email], fail_silently=False)

        return f'✅ Отправлено уведомлений: {len(user_emails)} для курса "{course.title}"'
    except Course.DoesNotExist:
        return f'❌ Курс с ID {course_id} не найден'
    except Exception as e:
        return f'❌ Ошибка отправки уведомлений: {str(e)}'
