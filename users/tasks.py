from celery import shared_task
from django.core.mail import send_mail

from config.settings import EMAIL_HOST_USER


@shared_task
def sending_an_email(email, message):
    send_mail(
        subject='Состояние подписки',
        message=message,
        from_email=EMAIL_HOST_USER,
        recipient_list=[email],
    )
