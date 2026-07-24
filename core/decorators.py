from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from functools import wraps

def inspector_required(view_func):
    """Декоратор для проверки прав инспектора"""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_rumc_inspector:
            from django.contrib import messages
            messages.error(request, 'У вас нет доступа к этой странице.')
            return redirect('index')
        return view_func(request, *args, **kwargs)
    return wrapper

def teacher_required(view_func):
    """Декоратор для проверки прав преподавателя"""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_teacher:
            from django.contrib import messages
            messages.error(request, 'У вас нет доступа к этой странице.')
            return redirect('index')
        return view_func(request, *args, **kwargs)
    return wrapper

def student_required(view_func):
    """Декоратор для проверки прав студента"""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_student:
            from django.contrib import messages
            messages.error(request, 'У вас нет доступа к этой странице.')
            return redirect('index')
        return view_func(request, *args, **kwargs)
    return wrapper

def grader_required(view_func):
    """Декоратор для проверки прав оценщика"""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_grader:
            from django.contrib import messages
            messages.error(request, 'У вас нет доступа к этой странице.')
            return redirect('index')
        return view_func(request, *args, **kwargs)
    return wrapper

def chief_required(view_func):
    """Декоратор для проверки прав руководителя РУМЦ"""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_rumc_chief:
            from django.contrib import messages
            messages.error(request, 'У вас нет доступа к этой странице.')
            return redirect('index')
        return view_func(request, *args, **kwargs)
    return wrapper