# core/services.py
import logging

from django.conf import settings
from django.core.mail import send_mail

from core.models import (
    Student,
    StudentDiscipline,
    Employee,
    User,
)

logger = logging.getLogger(__name__)


def send_student_registration_notification(student, temp_password):
    """Отправка уведомления студенту о регистрации."""
    if not student.email:
        return False

    subject = "Регистрация в системе РУМЦ НСО"
    body = (
        f"Добрый день, {student.familiya} {student.imya}!\n\n"
        "Вы были зарегистрированы в системе мониторинга студентов "
        "с особыми образовательными потребностями.\n\n"
        "Ваши временные учетные данные:\n"
        f"Логин: {student.email}\n"
        f"Пароль: {temp_password}\n\n"
    )

    if student.rekomendacii_dlya_studenta:
        body += f"Рекомендации для вас:\n{student.rekomendacii_dlya_studenta}\n\n"

    body += (
        "Пожалуйста, войдите в систему и смените пароль при первом входе.\n"
        "Ссылка для входа: http://localhost:8000/\n\n"
        "С уважением, РУМЦ НСО"
    )

    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [student.email])
        return True
    except Exception as e:
        logger.error(f"Failed to send email to student {student.email}: {e}")
        return False


def send_teacher_assignment_notification(employee, student):
    """
    Уведомление преподавателю (Employee с role='teacher') о назначении студента.
    """
    if not employee.user or not employee.user.email:
        return False

    subject = "Вам назначен новый студент с ООП"
    body = (
        f"Уважаемый(ая) {employee.familiya} {employee.imya} {employee.otchestvo or ''}!\n\n"
        "Вам назначен новый студент с особыми образовательными потребностями:\n\n"
        f"Студент: {student.familiya} {student.imya} {student.otchestvo or ''}\n"
        f"Факультет: {student.fakultet}\n"
        f"Группа: {student.group}\n"
        f"Курс: {student.kurs}\n"
    )

    if student.rekomendacii_dlya_prepodavatelya:
        body += (
            f"\nРекомендации для преподавателя:\n"
            f"{student.rekomendacii_dlya_prepodavatelya}\n\n"
        )

    body += (
        "Пожалуйста, войдите в систему для просмотра полной информации.\n"
        "Ссылка для входа: http://localhost:8000/\n\n"
        "С уважением, РУМЦ НСО"
    )

    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [employee.user.email])
        return True
    except Exception as e:
        logger.error(
            f"Failed to send email to teacher {employee.user.email}: {e}"
        )
        return False


def send_critical_status_notification(report):
    """Уведомление о критическом статусе студента (только почтой)."""
    rumc_chiefs = User.objects.filter(role="rumc_chief")
    inspectors = User.objects.filter(
        role="rumc_inspector", institution=report.student.institution
    )

    recipients = list(rumc_chiefs) + list(inspectors)

    subject = f"КРИТИЧЕСКИЙ СТАТУС: {report.student}"
    body = (
        "ВНИМАНИЕ! Студент имеет критический статус успеваемости.\n\n"
        f"Студент: {report.student}\n"
        f"Учебное заведение: {report.student.institution.nazvanie}\n"
        f"Факультет: {report.student.fakultet}\n"
        f"Группа: {report.student.group}\n"
        f"Статус: {report.get_status_display()}\n"
        f"Семестр: {report.semester}\n"
    )

    if report.comments:
        body += f"Комментарии: {report.comments}\n"

    body += (
        f"\nОтчет загружен: {report.uploaded_at.strftime('%d.%m.%Y %H:%M')}\n"
    )

    for recipient in recipients:
        if not recipient.email:
            continue

        try:
            send_mail(
                subject,
                body,
                settings.DEFAULT_FROM_EMAIL,
                [recipient.email],
            )
        except Exception as e:
            logger.error(
                f"Failed to send critical status notification to {recipient.email}: {e}"
            )


def create_system_notification(user, title, message, related_object=None):
    """
    Заглушка: системные уведомления в БД пока не сохраняются.
    Можно заменить на реальную модель Notification позже.
    """
    logger.info(
        f"[NOTIFICATION] user={getattr(user, 'id', None)} "
        f"title={title!r} message={message!r} "
        f"related={related_object}"
    )
    return {
        "user": user,
        "title": title,
        "message": message,
        "related_object": related_object,
    }


def get_student_analytics(student):
    reports = student.reports.all()

    ok_count = reports.filter(status="ok").count()
    minor_count = reports.filter(status="minor").count()
    critical_count = reports.filter(status="critical").count()
    expel_count = reports.filter(status="expel").count()

    # Есть ли в учреждении хотя бы один преподаватель
    has_teacher = Employee.objects.filter(
        institution=student.institution,
        role="teacher",
    ).exists()

    disciplines_count = StudentDiscipline.objects.filter(
        student=student
    ).count()

    score = 0
    reasons = []
    recommendations = []

    if minor_count > 0:
        score += minor_count * 15
        reasons.append(f"Задолженности: {minor_count}")

    if critical_count > 0:
        score += critical_count * 30
        reasons.append(f"Критические отчеты: {critical_count}")

    if expel_count > 0:
        score += expel_count * 50
        reasons.append(f"Риск отчисления: {expel_count}")

    if not has_teacher:
        score += 15
        reasons.append("Не назначен преподаватель")
        recommendations.append("Назначить преподавателя сопровождения")

    if disciplines_count == 0:
        score += 10
        reasons.append("Не назначены дисциплины")
        recommendations.append("Проверить назначение дисциплин")

    if student.disability_category != "none" and not student.special_conditions:
        score += 10
        reasons.append("Не заполнены особые условия обучения")
        recommendations.append("Заполнить особые условия обучения")

    if critical_count > 0 or expel_count > 0:
        recommendations.append("Связаться с ответственным за оценки")
        recommendations.append("Проверить актуальность отчетов успеваемости")

    if score >= 60:
        risk_level = "high"
        risk_label = "Высокий"
    elif score >= 30:
        risk_level = "medium"
        risk_label = "Средний"
    else:
        risk_level = "low"
        risk_label = "Низкий"

    return {
        "student": student,
        "score": score,
        "risk_level": risk_level,
        "risk_label": risk_label,
        "reports_total": reports.count(),
        "ok_count": ok_count,
        "minor_count": minor_count,
        "critical_count": critical_count,
        "expel_count": expel_count,
        "has_teacher": has_teacher,
        "disciplines_count": disciplines_count,
        "reasons": reasons,
        "recommendations": list(dict.fromkeys(recommendations)),
    }


def get_institution_analytics(institution):
    students = Student.objects.filter(
        institution=institution
    ).order_by("familiya", "imya", "otchestvo")

    items = [get_student_analytics(student) for student in students]
    items.sort(key=lambda x: x["score"], reverse=True)

    total = len(items)
    high = sum(1 for x in items if x["risk_level"] == "high")
    medium = sum(1 for x in items if x["risk_level"] == "medium")
    low = sum(1 for x in items if x["risk_level"] == "low")

    return {
        "total_students": total,
        "high_risk": high,
        "medium_risk": medium,
        "low_risk": low,
        "top_students": items[:20],
        "all_students": items,
    }
