from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from ..decorators import student_required

@login_required
@student_required
def student_dashboard(request):
    """Личный кабинет студента"""
    print(f"=== DEBUG STUDENT DASHBOARD ===")
    print(f"User: {request.user.username}")
    print(f"Role: {request.user.role}")
    print(f"Has student_profile: {hasattr(request.user, 'student_profile')}")
    print(f"User attributes: {dir(request.user)}")
    print("================================")
    
    # Получаем профиль студента
    if not hasattr(request.user, 'student_profile'):
        messages.error(request, 'Профиль студента не найден. Обратитесь к администратору.')
        print(f"DEBUG: No student_profile found for user {request.user.username}")
        return redirect('index')
    
    student = request.user.student_profile
    print(f"DEBUG: Student profile found: {student}")

    context = {
        'student': student,
    }
    return render(request, 'core/student/dashboard.html', context)