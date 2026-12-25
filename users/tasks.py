from celery import shared_task
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.utils import timezone
from datetime import timedelta

from config.settings import EMAIL_HOST_USER


@shared_task
def sending_an_email(email, message):
    """Отправляет сообщение о состоянии подписки"""

    send_mail(
        subject='Состояние подписки',
        message=message,
        from_email=EMAIL_HOST_USER,
        recipient_list=[email],
    )

User = get_user_model()

@shared_task
def block_inactive_users():
    """Блокирует пользователей, не заходивших более месяца."""

    month_ago = timezone.now() - timedelta(days=30)
    blocked = User.objects.filter(is_active=True, last_login__lt=month_ago)

    return f"Заблокировано пользователей: {blocked.update(is_active=False)}"