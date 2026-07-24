from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib import messages

@login_required
def grader_dashboard(request):
    """Личный кабинет оценщика"""
    if not request.user.is_grader:
        messages.error(request, 'У вас нет доступа к этой странице.')
        return redirect('index')
    
    return render(request, 'core/grader/dashboard.html')

@login_required
def upload_report(request):
    """Загрузка отчета оценщиком"""
    if not request.user.is_grader:
        messages.error(request, 'У вас нет доступа к этой странице.')
        return redirect('index')
    
    return render(request, 'core/grader/upload_report.html')

@login_required
def my_reports(request):
    """Мои отчеты оценщика"""
    if not request.user.is_grader:
        messages.error(request, 'У вас нет доступа к этой странице.')
        return redirect('index')
    
    return render(request, 'core/grader/my_reports.html')