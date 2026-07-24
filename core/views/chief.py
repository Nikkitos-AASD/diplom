from django.shortcuts import render
from django.contrib.auth.decorators import login_required

@login_required
def rumc_chief_dashboard(request):
    return render(request, 'core/rumc_chief/dashboard.html')

@login_required
def register_institution(request):
    return render(request, 'core/rumc_chief/register_institution.html')

@login_required
def register_employee(request):
    return render(request, 'core/rumc_chief/register_employee.html')

@login_required
def generate_report(request):
    return render(request, 'core/rumc_chief/generate_report.html')

@login_required
def institution_list(request):
    return render(request, 'core/rumc_chief/institution_list.html')

@login_required
def employee_list(request):
    return render(request, 'core/rumc_chief/employee_list.html')