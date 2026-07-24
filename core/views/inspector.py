import random
import string

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from core.decorators import inspector_required
from core.forms import (
    DisciplineForm,
    EducationalInstitutionForm,
    EmployeeForm,
    HearingImpairmentForm,
    ODAImpairmentForm,
    StudentDisabilityForm,
    StudentRegistrationForm,
    VisionImpairmentForm,
    StudentDisciplineForm,
    EmployeeDisciplineForm,
)
from core.models import (
    Discipline,
    EducationalInstitution,
    Employee,
    ProgressReport,
    Student,
    StudentDiscipline,
    EmployeeDiscipline,
    User,
)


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


def generate_temp_password():
    return "".join(random.choices(string.ascii_letters + string.digits, k=10))


def send_student_credentials_email(student, email, temp_password, request):
    try:
        login_url = request.build_absolute_uri(reverse("login"))

        send_mail(
            subject="Регистрация в системе РУМЦ НСО",
            message=f"""
Добро пожаловать в систему РУМЦ НСО!

Вы были зарегистрированы как студент.

Ваши данные для входа:
Email (логин): {email}
Пароль: {temp_password}

Для входа перейдите по ссылке: {login_url}

Информация о вас:
ФИО: {student.familiya} {student.imya} {student.otchestvo or ""}
Учебное заведение: {student.institution.nazvanie if student.institution else "Не указано"}
Группа: {student.group or "Не указана"}
Курс: {student.kurs or "Не указан"}

После первого входа рекомендуется сменить пароль.

С уважением,
Команда РУМЦ НСО
            """,
            from_email="noreply@rumc-nso.ru",
            recipient_list=[email],
            fail_silently=False,
        )
        return True
    except Exception:
        return False


def send_employee_credentials_email(employee, temp_password, request):
    try:
        login_url = request.build_absolute_uri(reverse("login"))

        send_mail(
            subject="Регистрация в системе РУМЦ НСО",
            message=f"""
Добро пожаловать в систему РУМЦ НСО!

Вы были зарегистрированы как сотрудник.

Ваши данные для входа:
Email (логин): {employee.email}
Пароль: {temp_password}

Информация о вас:
ФИО: {employee.familiya} {employee.imya} {employee.otchestvo or ""}
Роль: {employee.get_role_display()}
Должность: {employee.dolzhnost or "Не указана"}
Факультет: {employee.fakultet or "Не указан"}
Кафедра: {employee.kafedra or "Не указана"}
Учебное заведение: {employee.institution.nazvanie if employee.institution else "Не указано"}

Для входа перейдите по ссылке: {login_url}

После первого входа рекомендуется сменить пароль.

С уважением,
Команда РУМЦ НСО
            """,
            from_email="noreply@rumc-nso.ru",
            recipient_list=[employee.email],
            fail_silently=False,
        )
        return True
    except Exception:
        return False


@login_required
@inspector_required
def inspector_dashboard(request):
    managed_institutions = request.user.managed_institutions.all()

    if managed_institutions.exists():
        students_count = Student.objects.filter(
            institution__in=managed_institutions
        ).count()
        employees_count = Employee.objects.filter(
            institution__in=managed_institutions
        ).count()
    else:
        current_institution = get_current_institution_for_inspector(request.user)
        if current_institution:
            students_count = Student.objects.filter(
                institution=current_institution
            ).count()
            employees_count = Employee.objects.filter(
                institution=current_institution
            ).count()
        else:
            students_count = Student.objects.count()
            employees_count = Employee.objects.count()

    disciplines_count = Discipline.objects.count()

    context = {
        "students_count": students_count,
        "employees_count": employees_count,
        "disciplines_count": disciplines_count,
        "managed_institutions": managed_institutions,
        "is_main_inspector": request.user.managed_institutions.count() == 0,
    }
    return render(request, "core/inspector/dashboard.html", context)


@login_required
@inspector_required
def register_student(request):
    if request.method == "POST":
        form = StudentRegistrationForm(request.POST, user=request.user)
        if form.is_valid():
            try:
                student = form.save(commit=False)

                institution = get_current_institution_for_inspector(request.user)
                if not institution:
                    messages.error(
                        request,
                        "Не удалось определить учебное заведение для студента.",
                    )
                    return render(
                        request,
                        "core/inspector/register_student.html",
                        {"form": form},
                    )

                student.institution = institution

                email = form.cleaned_data.get("email")
                if not email:
                    email = (
                        f"{student.familiya.lower()}."
                        f"{student.imya.lower()}@edu.ru"
                    )

                if User.objects.filter(email=email).exists():
                    messages.error(
                        request, "Пользователь с таким email уже существует."
                    )
                    return render(
                        request,
                        "core/inspector/register_student.html",
                        {"form": form},
                    )

                temp_password = generate_temp_password()

                user = User.objects.create_user(
                    username=email,
                    email=email,
                    password=temp_password,
                    first_name=student.imya,
                    last_name=student.familiya,
                    role="student",
                    institution=institution,
                    is_active=True,
                )

                student.user = user
                student.save()

                email_sent = send_student_credentials_email(
                    student, email, temp_password, request
                )

                if email_sent:
                    messages.success(
                        request,
                        f"Студент {student.familiya} {student.imya} успешно зарегистрирован! "
                        f"Письмо отправлено на {email}.",
                    )
                else:
                    messages.warning(
                        request,
                        "Студент зарегистрирован, но не удалось отправить email.",
                    )

                return redirect("student_list")

            except Exception as e:
                messages.error(
                    request, f"Ошибка при регистрации студента: {str(e)}"
                )
                if "user" in locals():
                    user.delete()
    else:
        form = StudentRegistrationForm(user=request.user)

    return render(
        request, "core/inspector/register_student.html", {"form": form}
    )


@login_required
@inspector_required
def update_impairment_info(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    impairment_type = request.GET.get("type", "general")

    if request.method == "POST":
        if impairment_type == "vision":
            form = VisionImpairmentForm(request.POST, instance=student)
        elif impairment_type == "hearing":
            form = HearingImpairmentForm(request.POST, instance=student)
        elif impairment_type == "oda":
            form = ODAImpairmentForm(request.POST, instance=student)
        else:
            form = StudentDisabilityForm(request.POST, instance=student)

        if form.is_valid():
            form.save()
            messages.success(
                request, "Информация о нарушениях здоровья обновлена"
            )
            return redirect("student_detail", student_id=student_id)
    else:
        if impairment_type == "vision":
            form = VisionImpairmentForm(instance=student)
        elif impairment_type == "hearing":
            form = HearingImpairmentForm(instance=student)
        elif impairment_type == "oda":
            form = ODAImpairmentForm(instance=student)
        else:
            form = StudentDisabilityForm(instance=student)

    context = {
        "form": form,
        "student": student,
        "impairment_type": impairment_type,
        "impairment_types": [
            ("general", "Общая информация"),
            ("vision", "Нарушения зрения"),
            ("hearing", "Нарушения слуха"),
            ("oda", "Нарушения ОДА"),
        ],
    }
    return render(
        request, "core/inspector/update_impairment.html", context
    )


@login_required
@inspector_required
def register_employee(request):
    institution = get_current_institution_for_inspector(request.user)
    if not institution:
        messages.error(
            request, "Не удалось определить учебное заведение для сотрудника."
        )
        return redirect("inspector_dashboard")

    if request.method == "POST":
        form = EmployeeForm(request.POST)
        if form.is_valid():
            user = None
            try:
                email = form.cleaned_data["email"]
                temp_password = generate_temp_password()

                user = User.objects.create_user(
                    username=email,
                    email=email,
                    password=temp_password,
                    first_name=form.cleaned_data["imya"],
                    last_name=form.cleaned_data["familiya"],
                    role=form.cleaned_data["role"],
                    institution=institution,
                    is_active=form.cleaned_data["is_active"],
                )

                employee = form.save(
                    institution=institution,
                    user=user,
                    commit=True,
                )

                email_sent = send_employee_credentials_email(
                    employee, temp_password, request
                )

                if email_sent:
                    messages.success(
                        request,
                        f"Сотрудник {employee.familiya} {employee.imya} "
                        f"успешно зарегистрирован. Письмо отправлено на {email}.",
                    )
                else:
                    messages.warning(
                        request,
                        "Сотрудник зарегистрирован, но не удалось отправить email.",
                    )

                return redirect("employee_list")

            except Exception as e:
                if user:
                    user.delete()
                messages.error(
                    request,
                    f"Ошибка при регистрации сотрудника: {str(e)}",
                )
    else:
        form = EmployeeForm()

    return render(
        request,
        "core/inspector/register_employee.html",
        {
            "form": form,
            "institution": institution,
        },
    )


@login_required
@inspector_required
def employee_list(request):
    institution = get_current_institution_for_inspector(request.user)
    if not institution:
        messages.error(request, "Не удалось определить учебное заведение.")
        return redirect("inspector_dashboard")

    employees = (
        Employee.objects.filter(institution=institution)
        .select_related("user")
        .order_by("familiya", "imya", "otchestvo")
    )

    return render(
        request,
        "core/inspector/employee_list.html",
        {
            "employees": employees,
            "institution": institution,
        },
    )


@login_required
@inspector_required
def assign_discipline(request):
    institution = get_current_institution_for_inspector(request.user)
    if not institution:
        messages.error(request, "Не удалось определить учебное заведение.")
        return redirect("inspector_dashboard")

    if request.method == "POST":
        form = StudentDisciplineForm(request.POST, institution=institution)
        if form.is_valid():
            form.save()
            messages.success(
                request, "Дисциплина успешно назначена студенту."
            )
            return redirect("student_disciplines")
    else:
        form = StudentDisciplineForm(institution=institution)

    return render(
        request,
        "core/inspector/assign_discipline.html",
        {"form": form},
    )


@login_required
@inspector_required
def assign_employee_discipline(request):
    institution = get_current_institution_for_inspector(request.user)
    if not institution:
        messages.error(request, "Не удалось определить учебное заведение.")
        return redirect("inspector_dashboard")

    if request.method == "POST":
        form = EmployeeDisciplineForm(request.POST, institution=institution)
        if form.is_valid():
            form.save()
            messages.success(
                request, "Дисциплина успешно назначена сотруднику."
            )
            return redirect("employee_disciplines")
    else:
        form = EmployeeDisciplineForm(institution=institution)

    return render(
        request,
        "core/inspector/assign_employee_discipline.html",
        {"form": form},
    )


@login_required
@inspector_required
def student_list(request):
    institution = get_current_institution_for_inspector(request.user)
    if not institution:
        messages.error(request, "Не удалось определить учебное заведение.")
        return redirect("inspector_dashboard")

    students = Student.objects.filter(institution=institution).order_by(
        "familiya", "imya", "otchestvo"
    )
    return render(
        request, "core/inspector/student_list.html", {"students": students}
    )


@login_required
@inspector_required
def student_disciplines(request):
    institution = get_current_institution_for_inspector(request.user)
    if not institution:
        messages.error(request, "Не удалось определить учебное заведение.")
        return redirect("inspector_dashboard")

    assignments = (
        StudentDiscipline.objects.filter(student__institution=institution)
        .select_related("student", "discipline")
        .order_by("student__familiya", "student__imya", "discipline__nazvanie")
    )

    return render(
        request,
        "core/inspector/student_disciplines.html",
        {"assignments": assignments},
    )


@login_required
@inspector_required
def employee_disciplines(request):
    institution = get_current_institution_for_inspector(request.user)
    if not institution:
        messages.error(request, "Не удалось определить учебное заведение.")
        return redirect("inspector_dashboard")

    assignments = (
        EmployeeDiscipline.objects.filter(employee__institution=institution)
        .select_related("employee", "discipline")
        .order_by(
            "employee__familiya", "employee__imya", "discipline__nazvanie"
        )
    )

    return render(
        request,
        "core/inspector/employee_disciplines.html",
        {"assignments": assignments},
    )


@login_required
@inspector_required
def discipline_list(request):
    disciplines = Discipline.objects.all().order_by("nazvanie")
    return render(
        request,
        "core/inspector/discipline_list.html",
        {"disciplines": disciplines},
    )


@login_required
@inspector_required
def institution_list(request):
    institutions = EducationalInstitution.objects.all().order_by("nazvanie")
    return render(
        request,
        "core/inspector/institution_list.html",
        {"institutions": institutions},
    )


@login_required
@inspector_required
def get_filtered_students(request):
    try:
        institution = get_current_institution_for_inspector(request.user)
        if not institution:
            return JsonResponse(
                {"error": "Не удалось определить учебное заведение."},
                status=400,
            )

        fakultet = request.GET.get("fakultet", "")
        kurs = request.GET.get("kurs", "")
        group = request.GET.get("group", "")

        students = Student.objects.filter(institution=institution)

        if fakultet:
            students = students.filter(fakultet__icontains=fakultet)
        if kurs:
            try:
                students = students.filter(kurs=int(kurs))
            except ValueError:
                pass
        if group:
            students = students.filter(group__icontains=group)

        student_list_data = []
        for student in students:
            student_list_data.append(
                {
                    "id": student.id,
                    "name": f"{student.familiya} {student.imya} {student.otchestvo or ''}".strip(),
                    "fakultet": student.fakultet or "Не указан",
                    "group": student.group or "Не указана",
                    "kurs": student.kurs or "Не указан",
                }
            )

        return JsonResponse({"students": student_list_data})

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


@login_required
@inspector_required
def create_discipline(request):
    if request.method == "POST":
        form = DisciplineForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request, "Дисциплина успешно создана."
            )
            return redirect("discipline_list")
    else:
        form = DisciplineForm()

    return render(
        request,
        "core/inspector/create_discipline.html",
        {"form": form},
    )


@login_required
@inspector_required
def create_institution(request):
    if request.method == "POST":
        form = EducationalInstitutionForm(request.POST)
        if form.is_valid():
            institution = form.save()

            inspector_name = form.cleaned_data.get("inspector_name")
            inspector_email = form.cleaned_data.get("inspector_email")

            if inspector_name and inspector_email:
                try:
                    name_parts = inspector_name.split()
                    last_name = name_parts[0]
                    first_name = name_parts[1] if len(name_parts) > 1 else ""

                    temp_password = generate_temp_password()

                    inspector_user = User.objects.create_user(
                        username=inspector_email,
                        email=inspector_email,
                        password=temp_password,
                        first_name=first_name,
                        last_name=last_name,
                        role="rumc_inspector",
                        institution=institution,
                        is_active=True,
                    )

                    institution.inspector = inspector_user
                    institution.save()

                    send_mail(
                        subject="Регистрация в системе РУМЦ НСО",
                        message=f"""
Добро пожаловать в систему РУМЦ НСО!

Вы были зарегистрированы как инспектор.

Ваши данные для входа:
Email (логин): {inspector_email}
Пароль: {temp_password}

Для входа используйте страницу авторизации системы.

С уважением,
Команда РУМЦ НСО
                        """,
                        from_email="noreply@rumc-nso.ru",
                        recipient_list=[inspector_email],
                        fail_silently=True,
                    )

                    messages.success(
                        request,
                        f"Инспектор {inspector_name} создан и привязан к учреждению.",
                    )

                except Exception as e:
                    institution.delete()
                    messages.error(
                        request,
                        f"Ошибка при создании инспектора: {str(e)}",
                    )
                    return render(
                        request,
                        "core/inspector/create_institution.html",
                        {"form": form},
                    )

            messages.success(
                request,
                f'Учебное заведение "{institution.nazvanie}" успешно создано.',
            )
            return redirect("institution_list")
    else:
        form = EducationalInstitutionForm()

    return render(
        request,
        "core/inspector/create_institution.html",
        {"form": form},
    )


@login_required
@inspector_required
def edit_institution(request, pk):
    institution = get_object_or_404(EducationalInstitution, pk=pk)

    if request.method == "POST":
        form = EducationalInstitutionForm(request.POST, instance=institution)
        if form.is_valid():
            institution = form.save()
            messages.success(
                request,
                f'Учебное заведение "{institution.nazvanie}" успешно обновлено.',
            )
            return redirect("institution_list")
    else:
        form = EducationalInstitutionForm(instance=institution)

    return render(
        request,
        "core/inspector/edit_institution.html",
        {
            "form": form,
            "institution": institution,
        },
    )
