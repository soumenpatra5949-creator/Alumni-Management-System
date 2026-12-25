from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Avg
from django.shortcuts import render
from profiles.models import AlumniProfile, EmploymentDetail, Qualification

@staff_member_required
def report_dashboard(request):
    context = {}
    
    # Report 1: Alumni count by department
    context['by_department'] = AlumniProfile.objects.values('department').annotate(
        count=Count('id')
    ).order_by('-count')
    
    # Report 2: Alumni count by graduation year
    context['by_year'] = AlumniProfile.objects.values('graduation_year').annotate(
        count=Count('id')
    ).order_by('graduation_year')
    
    # Report 3: Current employment organisation distribution (Top 20)
    context['by_organisation'] = EmploymentDetail.objects.filter(
        is_current=True
    ).values('organisation').annotate(
        count=Count('id')
    ).order_by('-count')[:20]
    
    # Report 4: Average salary by department (current positions only)
    context['avg_salary_by_dept'] = EmploymentDetail.objects.filter(
        is_current=True, present_salary__isnull=False
    ).values('profile__department').annotate(
        avg_salary=Avg('present_salary')
    ).order_by('-avg_salary')
    
    # Report 5: Qualification type statistics
    context['by_qualification'] = Qualification.objects.values('qual_type').annotate(
        count=Count('id')
    )
    
    return render(request, 'reports/dashboard.html', context)