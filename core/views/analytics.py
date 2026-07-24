from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from core.decorators import inspector_required
from core.models import Student
from core.services import get_institution_analytics, get_student_analytics


def get_current_institution_for_inspector(user):
    inst = getattr(user, "institution", None)
    if inst:
        return inst

    managed = getattr(user, "managed_institutions", None)
    if managed:
        qs = managed.all()
        if qs.exists():
            return qs.first()

    return None


@login_required
@inspector_required
def analytics_dashboard(request):
    institution = get_current_institution_for_inspector(request.user)
    if not institution:
        messages.error(request, "Не удалось определить учебное заведение.")
        return redirect("inspector_dashboard")

    analytics = get_institution_analytics(institution)

    return render(
        request,
        "core/inspector/analytics_dashboard.html",
        {
            "institution": institution,
            "analytics": analytics,
        },
    )


@login_required
@inspector_required
def student_analytics_detail(request, student_id):
    institution = get_current_institution_for_inspector(request.user)
    if not institution:
        messages.error(request, "Не удалось определить учебное заведение.")
        return redirect("inspector_dashboard")

    student = get_object_or_404(Student, id=student_id, institution=institution)
    analytics = get_student_analytics(student)

    return render(
        request,
        "core/inspector/student_analytics_detail.html",
        {
            "student": student,
            "analytics": analytics,
            "institution": institution,
        },
    )
