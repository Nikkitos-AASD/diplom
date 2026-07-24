from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models


class EducationalInstitution(models.Model):
    nazvanie = models.CharField(max_length=255, verbose_name="Название вуза")
    adres = models.TextField(blank=True, verbose_name="Адрес")
    telefon = models.CharField(max_length=20, blank=True, verbose_name="Телефон")
    email = models.EmailField(blank=True, verbose_name="Email")
    rector = models.CharField(max_length=255, blank=True, verbose_name="Ректор")
    created_at = models.DateTimeField(auto_now_add=True)

    inspector = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={"role": "rumc_inspector"},
        verbose_name="Ответственный инспектор",
        related_name="managed_institutions",
    )

    class Meta:
        verbose_name = "Учебное заведение"
        verbose_name_plural = "Учебные заведения"
        ordering = ["nazvanie"]

    def __str__(self):
        return self.nazvanie


class User(AbstractUser):
    ROLES = [
        ("rumc_chief", "Руководитель РУМЦ"),
        ("rumc_inspector", "Инспектор РУМЦ"),
        ("dean", "Деканат"),
        ("grader", "Ответственный за оценки"),
        ("teacher", "Преподаватель"),
        ("student", "Студент"),
    ]

    role = models.CharField(max_length=20, choices=ROLES, default="student")
    phone = models.CharField(max_length=20, blank=True, null=True)
    position = models.CharField(max_length=250, blank=True, null=True)

    institution = models.ForeignKey(
        EducationalInstitution,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="users",
    )

    needs_password_change = models.BooleanField(default=True)

    def __str__(self):
        name = self.get_full_name()
        return f"{name} ({self.get_role_display()})" if name else self.username

    @property
    def is_rumc_chief(self):
        return self.role == "rumc_chief"

    @property
    def is_rumc_inspector(self):
        return self.role == "rumc_inspector"

    @property
    def is_dean(self):
        return self.role == "dean"

    @property
    def is_grader(self):
        return self.role == "grader"

    @property
    def is_teacher(self):
        return self.role == "teacher"

    @property
    def is_student(self):
        return self.role == "student"

    @property
    def has_student_profile(self):
        return hasattr(self, "student_profile")

    @property
    def has_employee_profile(self):
        return hasattr(self, "employee_profile")


class Student(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="student_profile",
        verbose_name="Пользователь",
    )

    familiya = models.CharField(max_length=100, verbose_name="Фамилия")
    imya = models.CharField(max_length=100, verbose_name="Имя")
    otchestvo = models.CharField(max_length=100, blank=True, verbose_name="Отчество")

    institution = models.ForeignKey(
        EducationalInstitution,
        on_delete=models.CASCADE,
        verbose_name="Учебное заведение",
        related_name="students",
    )

    phone = models.CharField(max_length=20, blank=True, verbose_name="Телефон")
    email = models.EmailField(blank=True, verbose_name="Email")

    fakultet = models.CharField(max_length=200, blank=True, verbose_name="Факультет")
    napravlenie_podgotovki = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Направление подготовки",
    )

    UROVEN_OBRAZOVANIYA_CHOICES = [
        ("bachelor", "Бакалавриат"),
        ("specialist", "Специалитет"),
        ("master", "Магистратура"),
        ("spo", "СПО"),
        ("postgraduate", "Аспирантура"),
    ]
    uroven_obrazovaniya = models.CharField(
        max_length=20,
        choices=UROVEN_OBRAZOVANIYA_CHOICES,
        blank=True,
        verbose_name="Уровень образования",
    )

    group = models.CharField(max_length=50, blank=True, verbose_name="Группа")
    kurs = models.IntegerField(blank=True, null=True, verbose_name="Курс")
    nomer_stud_bileta = models.CharField(
        max_length=50,
        blank=True,
        verbose_name="Номер студенческого билета",
    )

    rekomendacii_dlya_studenta = models.TextField(
        blank=True,
        verbose_name="Рекомендации для студента",
    )
    rekomendacii_dlya_prepodavatelya = models.TextField(
        blank=True,
        verbose_name="Рекомендации для преподавателя",
    )

    DISABILITY_CATEGORIES = [
        ("none", "Нет"),
        ("ovz", "ОВЗ"),
        ("invalid", "Инвалид"),
        ("child_invalid", "Ребенок-инвалид"),
        ("childhood_invalid", "Инвалид детства"),
        ("childhood_invalid_from_childhood", "Инвалид с детства"),
    ]

    DISABILITY_GROUPS = [
        (None, "Нет группы"),
        (1, "1 группа"),
        (2, "2 группа"),
        (3, "3 группа"),
    ]

    VISION_IMPAIRMENTS = [
        ("none", "Нет нарушений"),
        ("low_vision", "Слабовидящий"),
        ("totally_blind", "Тотально незрячий"),
    ]

    HEARING_IMPAIRMENTS = [
        ("none", "Нет нарушений"),
        ("hard_of_hearing_rja", "Слабослышащий владеющий РЖЯ"),
        ("hard_of_hearing_no_rja", "Слабослышащий не владеющий РЖЯ"),
        ("deaf_rja", "Глухой владеющий РЖЯ"),
        ("deaf_no_rja", "Глухой не владеющий РЖЯ"),
        ("hard_of_hearing_ci", "Слабослышащий кохлеарно имплантированный"),
        ("deaf_ci", "Глухой кохлеарно имплантированный"),
    ]

    ODA_IMPAIRMENTS = [
        ("none", "Нет нарушений"),
        ("wheelchair", "Передвигается на коляске"),
        ("walker", "Использует ходунки"),
        ("cane", "Использует трость"),
        ("other_mobility", "Другие нарушения ОДА"),
    ]

    disability_category = models.CharField(
        max_length=50,
        choices=DISABILITY_CATEGORIES,
        default="none",
        verbose_name="Категория",
    )

    disability_group = models.IntegerField(
        choices=DISABILITY_GROUPS,
        null=True,
        blank=True,
        verbose_name="Группа инвалидности",
    )

    disability_document = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Документ об инвалидности",
    )
    disability_expiry_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Срок действия инвалидности",
    )

    vision_impairment = models.CharField(
        max_length=50,
        choices=VISION_IMPAIRMENTS,
        default="none",
        verbose_name="Нарушения зрения",
    )

    hearing_impairment = models.CharField(
        max_length=50,
        choices=HEARING_IMPAIRMENTS,
        default="none",
        verbose_name="Нарушения слуха",
    )

    oda_impairment = models.CharField(
        max_length=50,
        choices=ODA_IMPAIRMENTS,
        default="none",
        verbose_name="Нарушения ОДА",
    )

    additional_impairments = models.TextField(
        blank=True,
        verbose_name="Другие нарушения здоровья",
    )

    special_conditions = models.TextField(
        blank=True,
        verbose_name="Особые условия обучения",
    )

    assistive_technology = models.TextField(
        blank=True,
        verbose_name="Технические средства реабилитации",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Студент"
        verbose_name_plural = "Студенты"
        ordering = ["familiya", "imya", "otchestvo"]
        indexes = [models.Index(fields=["familiya", "imya"])]

    def clean(self):
        if self.user_id and self.user.role != "student":
            raise ValidationError("Для профиля Student у пользователя должна быть роль 'student'.")

    def save(self, *args, **kwargs):
        if self.user_id and self.user.role != "student":
            self.user.role = "student"
            self.user.save(update_fields=["role"])
        super().save(*args, **kwargs)

    def __str__(self):
        fio = f"{self.familiya} {self.imya}"
        if self.otchestvo:
            fio += f" {self.otchestvo}"
        return fio


class Employee(models.Model):
    ROLE_CHOICES = [
        ("teacher", "Преподаватель"),
        ("grader", "Ответственный за оценки"),
        ("dean", "Деканат"),
    ]

    institution = models.ForeignKey(
        EducationalInstitution,
        on_delete=models.CASCADE,
        related_name="employees",
        verbose_name="Учреждение",
    )
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="employee_profile",
        verbose_name="Пользователь",
    )

    familiya = models.CharField(max_length=150, verbose_name="Фамилия")
    imya = models.CharField(max_length=150, verbose_name="Имя")
    otchestvo = models.CharField(max_length=150, blank=True, verbose_name="Отчество")
    email = models.EmailField(unique=True, verbose_name="Email")

    fakultet = models.CharField(max_length=255, blank=True, verbose_name="Факультет")
    kafedra = models.CharField(max_length=255, blank=True, verbose_name="Кафедра")
    dolzhnost = models.CharField(max_length=255, blank=True, verbose_name="Должность")

    role = models.CharField(
        max_length=30,
        choices=ROLE_CHOICES,
        default="teacher",
        verbose_name="Роль",
    )
    is_active = models.BooleanField(default=True, verbose_name="Активен")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"
        ordering = ["familiya", "imya", "otchestvo"]

    def clean(self):
        if self.user_id and self.user.role != self.role:
            raise ValidationError("Роль пользователя должна совпадать с ролью сотрудника.")

    def save(self, *args, **kwargs):
        if self.user_id and self.user.role != self.role:
            self.user.role = self.role
            self.user.save(update_fields=["role"])
        super().save(*args, **kwargs)

    def __str__(self):
        fio = f"{self.familiya} {self.imya}"
        if self.otchestvo:
            fio += f" {self.otchestvo}"
        return fio


class Discipline(models.Model):
    TYPE_CHOICES = [
        ("required", "Обяз."),
        ("elective", "Электив"),
    ]

    name = models.CharField("Наименование дисциплины", max_length=255)
    credits = models.DecimalField("З.е.", max_digits=4, decimal_places=1, default=0)
    hours_semester = models.IntegerField("Часов в семестр", default=0)
    lectures_hours = models.IntegerField("Лекции", default=0)
    practice_hours = models.IntegerField("Практика", default=0)
    lab_hours = models.IntegerField("Лаб. работы", default=0)

    has_kp = models.BooleanField("КП", default=False)
    has_kr = models.BooleanField("КР", default=False)
    has_rgr = models.BooleanField("РГР", default=False)
    has_tests = models.BooleanField("Контр. работы", default=False)
    has_exam = models.BooleanField("Экзамен", default=False)
    has_pass = models.BooleanField("Зачёт", default=False)

    type = models.CharField(
        "Тип",
        max_length=20,
        choices=TYPE_CHOICES,
        default="required",
    )

    kafedra = models.CharField("Кафедра", max_length=255, blank=True, default="")

    class Meta:
        verbose_name = "Дисциплина"
        verbose_name_plural = "Дисциплины"
        ordering = ["name"]

    def __str__(self):
        return self.name


class StudentDiscipline(models.Model):
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        verbose_name="Студент",
        related_name="student_disciplines",
    )
    discipline = models.ForeignKey(
        Discipline,
        on_delete=models.CASCADE,
        verbose_name="Дисциплина",
        related_name="student_disciplines",
    )
    semester = models.IntegerField(verbose_name="Семестр")
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Дисциплина студента"
        verbose_name_plural = "Дисциплины студентов"
        constraints = [
            models.UniqueConstraint(
                fields=["student", "discipline", "semester"],
                name="uq_student_discipline_semester",
            ),
        ]
        ordering = ["semester", "discipline__name"]

    def __str__(self):
        return f"{self.student} - {self.discipline} ({self.semester} семестр)"


class EmployeeDiscipline(models.Model):
    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        verbose_name="Преподаватель",
        related_name="employee_disciplines",
        limit_choices_to={"role": "teacher"},
    )
    discipline = models.ForeignKey(
        Discipline,
        on_delete=models.CASCADE,
        verbose_name="Дисциплина",
        related_name="employee_disciplines",
    )
    academic_year = models.CharField(max_length=9, verbose_name="Учебный год")
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Назначение дисциплины преподавателю"
        verbose_name_plural = "Назначения дисциплин преподавателям"
        constraints = [
            models.UniqueConstraint(
                fields=["employee", "discipline", "academic_year"],
                name="uq_employee_discipline_year",
            ),
        ]
        ordering = ["-academic_year", "discipline__name"]

    def __str__(self):
        return f"{self.employee} - {self.discipline} ({self.academic_year})"


class ProgressReport(models.Model):
    STATUS_CHOICES = [
        ("ok", "Не имеет проблем в обучении"),
        ("minor", "Имеет задолженности - ситуация не критическая"),
        ("critical", "Имеет задолженности - ситуация критическая"),
        ("expel", "Готовится к отчислению"),
    ]

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="reports",
        verbose_name="Студент",
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="uploaded_reports",
        verbose_name="Загрузил",
    )
    file = models.FileField(upload_to="reports/%Y/%m/%d/", verbose_name="Файл отчета")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="ok", verbose_name="Статус")
    semester = models.CharField(max_length=50, blank=True, null=True, verbose_name="Семестр")
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата загрузки")
    comments = models.TextField(blank=True, null=True, verbose_name="Комментарии")

    class Meta:
        verbose_name = "Отчет успеваемости"
        verbose_name_plural = "Отчеты успеваемости"
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["uploaded_at"]),
        ]
        ordering = ["-uploaded_at"]

    def __str__(self):
        return f"Отчет {self.id} для {self.student}"
class EmployeeDiscipline(models.Model):
    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        verbose_name="Преподаватель",
        related_name="employee_disciplines",
        limit_choices_to={"role": "teacher"},
    )
    discipline = models.ForeignKey(
        Discipline,
        on_delete=models.CASCADE,
        verbose_name="Дисциплина",
        related_name="employee_disciplines",
    )
    academic_year = models.CharField(max_length=9, verbose_name="Учебный год")
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Назначение дисциплины преподавателю"
        verbose_name_plural = "Назначения дисциплин преподавателям"
        constraints = [
            models.UniqueConstraint(
                fields=["employee", "discipline", "academic_year"],
                name="uq_employee_discipline_year",
            ),
        ]
