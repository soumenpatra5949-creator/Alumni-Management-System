from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from profiles.models import AlumniProfile

@login_required
def search_alumni(request):
    queryset = AlumniProfile.objects.select_related('user').prefetch_related('employments', 'qualifications')

    name = request.GET.get('name', '').strip()
    department = request.GET.get('department', '').strip()
    year = request.GET.get('year', '').strip()
    organisation = request.GET.get('organisation', '').strip()
    qual_type = request.GET.get('qual_type', '').strip()
    salary_min = request.GET.get('salary_min', '').strip()
    salary_max = request.GET.get('salary_max', '').strip()

    if name:
        queryset = queryset.filter(
            Q(full_name__icontains=name) | Q(user__email__icontains=name)
        )
    if department:
        queryset = queryset.filter(department__icontains=department)
    if year:
        queryset = queryset.filter(postgraduation_year=year)
    if organisation:
        queryset = queryset.filter(
            employments__organisation__icontains=organisation,
            employments__is_current=True,
        ).distinct()
    if qual_type:
        queryset = queryset.filter(qualifications__qual_type=qual_type).distinct()
    if salary_min:
        queryset = queryset.filter(employments__present_salary__gte=salary_min, employments__is_current=True).distinct()
    if salary_max:
        queryset = queryset.filter(employments__present_salary__lte=salary_max, employments__is_current=True).distinct()

    page_obj = Paginator(queryset.order_by('full_name'), 12).get_page(request.GET.get('page'))

    return render(request, 'directory/search.html', {
        'page_obj': page_obj,
        'filters': request.GET,
        'departments': AlumniProfile.objects.exclude(department='').values_list('department', flat=True).distinct().order_by('department'),
        'years': AlumniProfile.objects.exclude(postgraduation_year__isnull=True).values_list('postgraduation_year', flat=True).distinct().order_by('-postgraduation_year'),
    })


@login_required
def alumni_detail(request, pk):
    alumni = get_object_or_404(
        AlumniProfile.objects.select_related('user').prefetch_related('employments', 'qualifications'),
        pk=pk,
    )
    return render(request, 'directory/detail.html', {'alumni': alumni})
