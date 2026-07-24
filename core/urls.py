from django.urls import path
from django.contrib.auth import views as auth_views

from .views.auth import index
from .views.inspector import (
    inspector_dashboard,
    student_list,
    register_student,
    register_employee,
    employee_list,
    discipline_list,
    create_discipline,
    assign_discipline,
    student_disciplines,
    institution_list as inspector_institution_list,
    create_institution,
    edit_institution,
    assign_employee_discipline,
    employee_disciplines,
    update_impairment_info,
    get_filtered_students,
)
from .views.teacher import teacher_dashboard
from .views.student import student_dashboard
from .views.grader import grader_dashboard
from .views.chief import rumc_chief_dashboard
from .views.dean import dean_dashboard
from .views.analytics import analytics_dashboard, student_analytics_detail


urlpatterns = [
    path("", index, name="index"),

    # Auth
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="login.html"),
        name="login",
    ),
    path(
        "change-password/",
        auth_views.PasswordChangeView.as_view(
            template_name="change_password.html",
            success_url="/",
        ),
        name="change_password",
    ),

    # Inspector dashboard
    path("inspector/dashboard/", inspector_dashboard, name="inspector_dashboard"),

    # Students
    path("inspector/students/", student_list, name="student_list"),
    path("inspector/register-student/", register_student, name="register_student"),
    path(
        "inspector/students/<int:student_id>/impairments/",
        update_impairment_info,
        name="update_impairment_info",
    ),
    path(
        "inspector/students/filter/",
        get_filtered_students,
        name="get_filtered_students",
    ),

    # Employees
    path("inspector/employees/", employee_list, name="employee_list"),
    path(
        "inspector/register-employee/",
        register_employee,
        name="register_employee",
    ),

    # Disciplines
    path("inspector/disciplines/", discipline_list, name="discipline_list"),
    path(
        "inspector/disciplines/create/",
        create_discipline,
        name="create_discipline",
    ),
    path(
        "inspector/disciplines/assign/student/",
        assign_discipline,
        name="assign_discipline",
    ),
    path(
        "inspector/disciplines/assign/employee/",
        assign_employee_discipline,
        name="assign_employee_discipline",
    ),
    path(
        "inspector/student-disciplines/",
        student_disciplines,
        name="student_disciplines",
    ),
    path(
        "inspector/employee-disciplines/",
        employee_disciplines,
        name="employee_disciplines",
    ),

    # Institutions
    path(
        "inspector/institutions/",
        inspector_institution_list,
        name="institution_list",
    ),
    path(
        "inspector/institutions/create/",
        create_institution,
        name="create_institution",
    ),
    path(
        "inspector/institutions/<int:pk>/edit/",
        edit_institution,
        name="edit_institution",
    ),

    # Dashboards
    path("teacher/dashboard/", teacher_dashboard, name="teacher_dashboard"),
    path("student/dashboard/", student_dashboard, name="student_dashboard"),
    path("grader/dashboard/", grader_dashboard, name="grader_dashboard"),
    path("rumc-chief/dashboard/", rumc_chief_dashboard, name="rumc_chief_dashboard"),
    path("dean/dashboard/", dean_dashboard, name="dean_dashboard"),

    # Analytics
    path(
        "inspector/analytics/",
        analytics_dashboard,
        name="analytics_dashboard",
    ),
    path(
        "inspector/analytics/student/<int:student_id>/",
        student_analytics_detail,
        name="student_analytics_detail",
    ),
]
