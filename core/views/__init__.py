from .auth import index, custom_login

from .chief import (
    rumc_chief_dashboard,
    register_institution,
    register_employee as chief_register_employee,
    generate_report,
    institution_list as chief_institution_list,
    employee_list as chief_employee_list,
)

from .inspector import (
    inspector_dashboard,
    register_student,
    register_employee as inspector_register_employee,
    update_impairment_info,
    assign_discipline,
    assign_employee_discipline,
    student_list,
    student_disciplines,
    employee_list as inspector_employee_list,
    employee_disciplines,
    discipline_list,
    institution_list as inspector_institution_list,
    get_filtered_students,
    create_discipline,
    create_institution,
    edit_institution,
)

from .teacher import teacher_dashboard
from .student import student_dashboard

from .grader import (
    grader_dashboard,
    upload_report,
    my_reports,
)

from .utils import (
    get_notifications,
    mark_notification_read,
)

__all__ = [
    "index",
    "custom_login",
    "rumc_chief_dashboard",
    "register_institution",
    "chief_register_employee",
    "generate_report",
    "chief_institution_list",
    "chief_employee_list",

    "inspector_dashboard",
    "register_student",
    "inspector_register_employee",
    "update_impairment_info",
    "assign_discipline",
    "assign_employee_discipline",
    "student_list",
    "student_disciplines",
    "inspector_employee_list",
    "employee_disciplines",
    "discipline_list",
    "inspector_institution_list",
    "get_filtered_students",
    "create_institution",
    "edit_institution",

    "teacher_dashboard",
    "student_dashboard",
    "grader_dashboard",
    "upload_report",
    "my_reports",
    "get_notifications",
    "mark_notification_read",
]
