# core/views/auth.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages 
from django.contrib.auth import login

def index(request):
    """Главная страница с редиректом на соответствующий дашборд"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    # Подробная отладочная информация
    print(f"=== DEBUG INDEX ===")
    print(f"User: {request.user.username}")
    print(f"Role: {request.user.role}")
    print(f"Full name: {request.user.get_full_name()}")
    print(f"Has teacher: {hasattr(request.user, 'teacher')}")
    print(f"Has student: {hasattr(request.user, 'student_profile')}")
    print(f"Is authenticated: {request.user.is_authenticated}")
    print(f"Is active: {request.user.is_active}")
    print("===================")
    
    # Определяем дашборд по роли пользователя
    if request.user.role == 'rumc_chief':
        print("Redirecting to rumc_chief_dashboard")
        return redirect('rumc_chief_dashboard')
    elif request.user.role == 'rumc_inspector':
        print("Redirecting to inspector_dashboard")
        return redirect('inspector_dashboard')
    elif request.user.role == 'teacher':
        print("Redirecting to teacher_dashboard")
        return redirect('teacher_dashboard')
    elif request.user.role == 'student':
        # Проверяем, есть ли профиль студента
        if hasattr(request.user, 'student_profile'):
            print("Redirecting to student_dashboard (has student profile)")
            return redirect('student_dashboard')
        else:
            print("Student role but no student profile - redirecting to login with error")
            from django.contrib import messages
            messages.error(request, 'Профиль студента не найден. Обратитесь к администратору.')
            return redirect('login')
    elif request.user.role == 'grader':
        print("Redirecting to grader_dashboard")
        return redirect('grader_dashboard')
    
    # Если роль не определена, пробуем по связанным моделям
    if hasattr(request.user, 'teacher'):
        print("Redirecting to teacher_dashboard (by teacher relation)")
        return redirect('teacher_dashboard')
    elif hasattr(request.user, 'student_profile'):
        print("Redirecting to student_dashboard (by student relation)")
        return redirect('student_dashboard')
    
    print("No role detected, redirecting to login")
    messages.error(request, 'Не удалось определить ваш профиль.')
    return redirect('login')

def custom_login(request):
    """Выход из системы с редиректом на страницу логина"""
    login(request)
    messages.success(request, 'Вы успешно вышли из системы.')
    return redirect('login')