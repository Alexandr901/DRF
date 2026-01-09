"""
Задачи Celery для приложения materials.
"""

from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from .services.stripe_service import StripeService
from users.models import Payment
import logging

logger = logging.getLogger(__name__)


@shared_task
def check_stripe_payments_status():
    """
    Проверяет статус платежей Stripe и обновляет их в базе данных.
    """
    try:
        # Находим платежи, которые ожидают оплаты и созданы в последние 7 дней
        cutoff_date = timezone.now() - timedelta(days=7)
        pending_payments = Payment.objects.filter(
            stripe_payment_status="pending",
            payment_date__gte=cutoff_date,
            stripe_session_id__isnull=False,
        )

        updated_count = 0
        for payment in pending_payments:
            try:
                session = StripeService.retrieve_session(payment.stripe_session_id)
                if payment.stripe_payment_status != session.payment_status:
                    payment.stripe_payment_status = session.payment_status
                    payment.save(update_fields=["stripe_payment_status"])
                    updated_count += 1
                    logger.info(
                        f"Обновлен статус платежа {payment.id}: {session.payment_status}"
                    )
            except Exception as e:
                logger.error(f"Ошибка при проверке платежа {payment.id}: {str(e)}")

        logger.info(
            f"Проверено {pending_payments.count()} платежей, обновлено {updated_count}"
        )
        return f"Обновлено {updated_count} из {pending_payments.count()} платежей"

    except Exception as e:
        logger.error(f"Ошибка при выполнении задачи проверки платежей: {str(e)}")
        raise


@shared_task
def send_payment_notification(payment_id):
    """
    Отправляет уведомление о создании платежа.
    """
    # Здесь можно добавить отправку email или уведомления
    logger.info(f"Уведомление о платеже {payment_id}")
    return f"Уведомление отправлено для платежа {payment_id}"


@shared_task
def cleanup_old_payments():
    """
    Очищает старые записи о платежах.
    """
    try:
        cutoff_date = timezone.now() - timedelta(days=365)
        deleted_count, _ = Payment.objects.filter(
            payment_date__lt=cutoff_date,
            stripe_payment_status__in=["failed", "canceled", "expired"],
        ).delete()

        logger.info(f"Удалено {deleted_count} старых платежей")
        return f"Удалено {deleted_count} старых платежей"

    except Exception as e:
        logger.error(f"Ошибка при очистке старых платежей: {str(e)}")
        raise


def send_course_update_notification():
    return None
