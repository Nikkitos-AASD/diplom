from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from core.models import (
    Student,
    Employee,
    Discipline,
    StudentDiscipline,
    EmployeeDiscipline,
)


@login_required
def dean_dashboard(request):
    institution = getattr(request.user, "institution", None)

    if institution:
        students_count = Student.objects.filter(
            institution=institution
        ).count()

        teachers_count = Employee.objects.filter(
            institution=institution,
            role="teacher",
        ).count()

        disciplines_count = Discipline.objects.count()

        # последние назначения дисциплин студентам и преподавателям
        student_assignments_qs = (
            StudentDiscipline.objects.filter(student__institution=institution)
            .select_related("student", "discipline")
            .order_by("-assigned_at")
        )

        employee_assignments_qs = (
            EmployeeDiscipline.objects.filter(employee__institution=institution)
            .select_related("employee", "discipline")
            .order_by("-assigned_at")
        )
    else:
        students_count = 0
        teachers_count = 0
        disciplines_count = 0
        student_assignments_qs = StudentDiscipline.objects.none()
        employee_assignments_qs = EmployeeDiscipline.objects.none()

    recent_student_assignments = student_assignments_qs[:5]
    recent_employee_assignments = employee_assignments_qs[:5]

    context = {
        "institution": institution,
        "students_count": students_count,
        "teachers_count": teachers_count,
        "disciplines_count": disciplines_count,
        "student_assignments_count": student_assignments_qs.count(),
        "employee_assignments_count": employee_assignments_qs.count(),
        "recent_student_assignments": recent_student_assignments,
        "recent_employee_assignments": recent_employee_assignments,
    }
    return render(request, "core/dean/dashboard.html", context)
