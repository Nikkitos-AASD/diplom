from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from core.models import (
    Student,
    Employee,
    EducationalInstitution,
    Discipline,
    StudentDiscipline,
    EmployeeDiscipline,
)

User = get_user_model()


class StudentRegistrationForm(forms.ModelForm):
    email = forms.EmailField(
        required=False,
        label="Email",
        help_text="Если не указан, будет сгенерирован автоматически",
        widget=forms.EmailInput(),
    )

    class Meta:
        model = Student
        fields = [
            "familiya",
            "imya",
            "otchestvo",
            "phone",
            "email",
            "fakultet",
            "napravlenie_podgotovki",
            "uroven_obrazovaniya",
            "group",
            "kurs",
            "nomer_stud_bileta",
            "disability_category",
            "disability_group",
            "disability_document",
            "disability_expiry_date",
            "vision_impairment",
            "hearing_impairment",
            "oda_impairment",
            "rekomendacii_dlya_studenta",
            "rekomendacii_dlya_prepodavatelya",
            "special_conditions",
            "assistive_technology",
            "additional_impairments",
        ]
        widgets = {
            "disability_expiry_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        # institution задаётся во view, поле в форме не нужно
        self.fields.pop("institution", None)

        for name, field in self.fields.items():
            widget = field.widget

            if name == "phone":
                widget.attrs.setdefault("placeholder", "+7 (___) ___-__-__")
            if name == "nomer_stud_bileta":
                widget.attrs.setdefault("placeholder", "Номер студенческого билета")

            if isinstance(widget, forms.Textarea):
                widget.attrs.setdefault("rows", 3)
                widget.attrs["class"] = (widget.attrs.get("class", "") + " form-control").strip()
            elif isinstance(widget, forms.Select):
                widget.attrs["class"] = (widget.attrs.get("class", "") + " form-select").strip()
            else:
                widget.attrs["class"] = (widget.attrs.get("class", "") + " form-control").strip()

        self.fields["disability_group"].required = False
        self.fields["disability_document"].required = False

    def clean(self):
        cleaned_data = super().clean()
        disability_category = cleaned_data.get("disability_category")
        disability_group = cleaned_data.get("disability_group")
        disability_document = cleaned_data.get("disability_document")

        if disability_category and disability_category != "none":
            if not disability_group:
                self.add_error(
                    "disability_group",
                    "Для выбранной категории необходимо указать группу инвалидности",
                )
            if not disability_document:
                self.add_error(
                    "disability_document",
                    "При указании категории инвалидности необходимо указать документ",
                )

        return cleaned_data


class StudentDisabilityForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            "disability_category",
            "disability_group",
            "disability_document",
            "disability_expiry_date",
            "additional_impairments",
        ]
        widgets = {
            "disability_expiry_date": forms.DateInput(attrs={"type": "date"}),
            "additional_impairments": forms.Textarea(attrs={"rows": 3, "class": "form-control"}),
            "disability_category": forms.Select(attrs={"class": "form-select"}),
            "disability_group": forms.Select(attrs={"class": "form-select"}),
            "disability_document": forms.TextInput(attrs={"class": "form-control"}),
        }


class VisionImpairmentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["vision_impairment", "assistive_technology", "special_conditions"]
        widgets = {
            "vision_impairment": forms.Select(attrs={"class": "form-select"}),
            "special_conditions": forms.Textarea(attrs={"rows": 4, "class": "form-control"}),
            "assistive_technology": forms.Textarea(attrs={"rows": 3, "class": "form-control"}),
        }


class HearingImpairmentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["hearing_impairment", "assistive_technology", "special_conditions"]
        widgets = {
            "hearing_impairment": forms.Select(attrs={"class": "form-select"}),
            "special_conditions": forms.Textarea(attrs={"rows": 4, "class": "form-control"}),
            "assistive_technology": forms.Textarea(attrs={"rows": 3, "class": "form-control"}),
        }


class ODAImpairmentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["oda_impairment", "assistive_technology", "special_conditions"]
        widgets = {
            "oda_impairment": forms.Select(attrs={"class": "form-select"}),
            "special_conditions": forms.Textarea(attrs={"rows": 4, "class": "form-control"}),
            "assistive_technology": forms.Textarea(attrs={"rows": 3, "class": "form-control"}),
        }


class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = [
            "familiya",
            "imya",
            "otchestvo",
            "email",
            "fakultet",
            "kafedra",
            "dolzhnost",
            "role",
            "is_active",
        ]
        widgets = {
            "familiya": forms.TextInput(attrs={"class": "form-control"}),
            "imya": forms.TextInput(attrs={"class": "form-control"}),
            "otchestvo": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "fakultet": forms.TextInput(attrs={"class": "form-control"}),
            "kafedra": forms.TextInput(attrs={"class": "form-control"}),
            "dolzhnost": forms.TextInput(attrs={"class": "form-control"}),
            "role": forms.Select(attrs={"class": "form-select"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def clean_email(self):
        email = self.cleaned_data.get("email")

        if Employee.objects.filter(email=email).exists():
            raise forms.ValidationError("Сотрудник с таким email уже зарегистрирован")

        if User.objects.filter(username=email).exists():
            raise forms.ValidationError("Пользователь с таким email уже существует в системе")

        return email

    def save(self, institution=None, user=None, commit=True):
        employee = super().save(commit=False)
        employee.institution = institution
        employee.user = user

        if commit:
            employee.save()

        return employee


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=20, required=False)
    position = forms.CharField(max_length=250, required=False)
    role = forms.ChoiceField(
        choices=User.ROLES,
        required=True,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    institution = forms.ModelChoiceField(
        queryset=EducationalInstitution.objects.all(),
        required=False,
        empty_label="Выберите учреждение",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password1",
            "password2",
            "first_name",
            "last_name",
            "phone",
            "position",
            "role",
            "institution",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field_name, field in self.fields.items():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = "form-select"
            else:
                field.widget.attrs["class"] = "form-control"


class DisciplineForm(forms.ModelForm):
    class Meta:
        model = Discipline
        fields = [
            "name",
            "credits",
            "hours_semester",
            "lectures_hours",
            "practice_hours",
            "lab_hours",
            "has_kp",
            "has_kr",
            "has_rgr",
            "has_tests",
            "has_exam",
            "has_pass",
            "type",
            "kafedra",
        ]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "credits": forms.NumberInput(attrs={"class": "form-control", "step": "0.5"}),
            "hours_semester": forms.NumberInput(attrs={"class": "form-control"}),
            "lectures_hours": forms.NumberInput(attrs={"class": "form-control"}),
            "practice_hours": forms.NumberInput(attrs={"class": "form-control"}),
            "lab_hours": forms.NumberInput(attrs={"class": "form-control"}),
            "has_kp": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "has_kr": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "has_rgr": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "has_tests": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "has_exam": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "has_pass": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "type": forms.Select(attrs={"class": "form-select"}),
            "kafedra": forms.TextInput(attrs={"class": "form-control"}),
        }


class StudentDisciplineForm(forms.ModelForm):
    class Meta:
        model = StudentDiscipline
        fields = ["student", "discipline", "semester"]
        widgets = {
            "student": forms.Select(attrs={"class": "form-select"}),
            "discipline": forms.Select(attrs={"class": "form-select"}),
            "semester": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
        }

    def __init__(self, *args, institution=None, **kwargs):
        super().__init__(*args, **kwargs)
        if institution is not None:
            self.fields["student"].queryset = Student.objects.filter(
                institution=institution
            ).order_by("familiya", "imya")
        else:
            self.fields["student"].queryset = Student.objects.all().order_by(
                "familiya", "imya"
            )

    def clean(self):
        cleaned_data = super().clean()
        student = cleaned_data.get("student")
        discipline = cleaned_data.get("discipline")
        semester = cleaned_data.get("semester")

        if student and discipline and semester:
            exists = StudentDiscipline.objects.filter(
                student=student,
                discipline=discipline,
                semester=semester,
            ).exists()
            if exists:
                raise forms.ValidationError(
                    "Эта дисциплина уже назначена студенту на данный семестр."
                )

        return cleaned_data


class EmployeeDisciplineForm(forms.ModelForm):
    class Meta:
        model = EmployeeDiscipline
        fields = ["employee", "discipline", "academic_year"]
        widgets = {
            "employee": forms.Select(attrs={"class": "form-select"}),
            "discipline": forms.Select(attrs={"class": "form-select"}),
            "academic_year": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "2025-2026"}
            ),
        }

    def __init__(self, *args, institution=None, **kwargs):
        super().__init__(*args, **kwargs)
        qs = Employee.objects.filter(role="teacher")
        if institution is not None:
            qs = qs.filter(institution=institution)
        self.fields["employee"].queryset = qs.order_by("familiya", "imya")

    def clean(self):
        cleaned_data = super().clean()
        employee = cleaned_data.get("employee")
        discipline = cleaned_data.get("discipline")
        academic_year = cleaned_data.get("academic_year")

        if employee and discipline and academic_year:
            exists = EmployeeDiscipline.objects.filter(
                employee=employee,
                discipline=discipline,
                academic_year=academic_year,
            ).exists()
            if exists:
                raise forms.ValidationError(
                    "Эта дисциплина уже назначена преподавателю на указанный учебный год."
                )

        return cleaned_data
class EducationalInstitutionForm(forms.ModelForm):
    inspector_name = forms.CharField(
        max_length=255,
        required=False,
        label="ФИО инспектора",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    inspector_email = forms.EmailField(
        required=False,
        label="Email инспектора",
        widget=forms.EmailInput(attrs={"class": "form-control"}),
    )

    class Meta:
        model = EducationalInstitution
        fields = [
            "nazvanie",
            "adres",
            "telefon",
            "email",
            "rector",
            "inspector",
        ]
        widgets = {
            "nazvanie": forms.TextInput(attrs={"class": "form-control"}),
            "adres": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "telefon": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "rector": forms.TextInput(attrs={"class": "form-control"}),
            "inspector": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["inspector"].required = False
 