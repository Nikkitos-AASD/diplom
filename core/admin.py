from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import (
    User,
    EducationalInstitution,
    Student,
    Employee,
    Discipline,
    StudentDiscipline,
    EmployeeDiscipline,
    ProgressReport,
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "role",
        "institution",
        "is_staff",
    )
    list_filter = ("role", "institution", "is_staff", "is_superuser")

    fieldsets = BaseUserAdmin.fieldsets + (
        (
            "Роль и дополнительные данные",
            {
                "fields": (
                    "role",
                    "institution",
                    "phone",
                    "position",
                    "needs_password_change",
                )
            },
        ),
    )


@admin.register(EducationalInstitution)
class EducationalInstitutionAdmin(admin.ModelAdmin):
    list_display = ("nazvanie", "telefon", "email", "rector")
    search_fields = ("nazvanie", "rector")
    list_filter = ()


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        "familiya",
        "imya",
        "otchestvo",
        "institution",
        "group",
        "kurs",
        "disability_category",
    )
    search_fields = ("familiya", "imya", "otchestvo", "nomer_stud_bileta")
    list_filter = ("institution", "disability_category", "uroven_obrazovaniya")


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = (
        "familiya",
        "imya",
        "otchestvo",
        "institution",
        "role",
        "dolzhnost",
        "email",
        "is_active",
    )
    search_fields = ("familiya", "имя", "otchestvo", "email")
    list_filter = ("institution", "role", "is_active")


@admin.register(Discipline)
class DisciplineAdmin(admin.ModelAdmin):
    list_display = ("name", "kafedra", "type", "credits", "hours_semester")
    search_fields = ("name", "kafedra")
    list_filter = ("type",)


@admin.register(StudentDiscipline)
class StudentDisciplineAdmin(admin.ModelAdmin):
    list_display = ("student", "discipline", "semester", "assigned_at")
    search_fields = ("student__familiya", "student__imya", "discipline__name")
    list_filter = ("semester", "discipline")


@admin.register(EmployeeDiscipline)
class EmployeeDisciplineAdmin(admin.ModelAdmin):
    list_display = ("employee", "discipline", "academic_year", "assigned_at")
    search_fields = ("employee__familiya", "employee__imya", "discipline__name")
    list_filter = ("academic_year", "discipline")


@admin.register(ProgressReport)
class ProgressReportAdmin(admin.ModelAdmin):
    list_display = ("student", "status", "semester", "uploaded_at", "uploaded_by")
    search_fields = ("student__familiya", "student__imya")
    list_filter = ("status", "uploaded_at")
