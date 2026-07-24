from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from ..models import Employee, Student, ProgressReport


@login_required
def teacher_dashboard(request):
    """Личный кабинет преподавателя (через Employee с role='teacher')."""
    if not request.user.is_teacher:
        messages.error(request, "У вас нет доступа к этой странице.")
        return redirect("index")

    # Профиль преподавателя как Employee
    try:
        teacher = Employee.objects.get(user=request.user, role="teacher")
    except Employee.DoesNotExist:
        messages.error(
            request,
            "Профиль преподавателя не найден. Обратитесь к администратору.",
        )
        return redirect("index")

    if teacher.institution_id is None:
        messages.error(
            request,
            "У преподавателя не указано учебное заведение. Обратитесь к администратору.",
        )
        return redirect("index")

    # Студенты этого вуза (простая версия без TeacherStudent)
    assigned_students = (
        Student.objects.filter(institution=teacher.institution)
        .select_related("institution", "user")
        .prefetch_related("reports")
        .distinct()
    )

    students_count = assigned_students.count()
    categories_count = (
        assigned_students.values("disability_category").distinct().count()
    )

    recent_reports = (
        ProgressReport.objects.filter(student__in=assigned_students)
        .select_related("student")
        .order_by("-uploaded_at")[:5]
    )

    context = {
        "teacher": teacher,
        "assigned_students": assigned_students,
        "students_count": students_count,
        "categories_count": categories_count,
        "recent_reports": recent_reports,
    }
    return render(request, "core/teacher/dashboard.html", context)
