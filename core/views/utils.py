from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.core.mail import send_mail
from django.urls import reverse
import secrets

from ..models import EducationalInstitution


def get_notifications(request):
    """Получение уведомлений (заглушка)."""
    return JsonResponse([], safe=False)


def mark_notification_read(request, notification_id):
    """Пометить уведомление как прочитанное (заглушка)."""
    return JsonResponse({"status": "success"})


def generate_activation_token():
    """Генерация токена активации."""
    return secrets.token_urlsafe(32)


def send_inspector_assignment_email(institution, request, temp_password=None):
    """Отправка email инспектору о назначении."""
    if not institution.inspector or not institution.inspector.email:
        return

    subject = "Назначение ответственным за учебное заведение"

    if temp_password:
        message = f"""
Уважаемый(ая) {institution.inspector.get_full_name()}!

Вы были назначены ответственным инспектором за учебное заведение:
- Название: {institution.nazvanie}
- Адрес: {institution.adres}
- Телефон: {institution.telefon}

Ваши данные для входа в систему:
Логин: {institution.inspector.email}
Пароль: {temp_password}

Ссылка для входа: {request.build_absolute_uri('/')}

Рекомендуем сменить пароль после первого входа.

С уважением,
Администрация РУМЦ
"""
    else:
        message = f"""
Уважаемый(ая) {institution.inspector.get_full_name()}!

Вы были назначены ответственным инспектором за учебное заведение:
- Название: {institution.nazvanie}
- Адрес: {institution.adres}
- Телефон: {institution.telefon}

Для работы перейдите в систему: {request.build_absolute_uri('/')}

С уважением,
Администрация РУМЦ
"""

    send_mail(
        subject,
        message,
        "noreply@rumc.ru",
        [institution.inspector.email],
        fail_silently=False,
    )
