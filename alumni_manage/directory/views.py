from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from profiles.models import AlumniProfile


@login_required
def search_alumni(request):
    queryset = AlumniProfile.objects.select_related('user').prefetch_related(
        'employments', 'qualifications', 'exam_qualifications'
    )

    name = request.GET.get('name', '').strip()
    department = request.GET.get('department', '').strip()
    category = request.GET.get('category', '').strip()
    year = request.GET.get('year', '').strip()
    organisation = request.GET.get('organisation', '').strip()
    qual_type = request.GET.get('qual_type', '').strip()
    exam = request.GET.get('exam', '').strip()
    salary_min = request.GET.get('salary_min', '').strip()
    salary_max = request.GET.get('salary_max', '').strip()

    if name:
        queryset = queryset.filter(
            Q(full_name__icontains=name) | Q(user__email__icontains=name)
        )

    if category:
        matching_depts = [
            dept for dept, cat in AlumniProfile.DEPARTMENT_CATEGORY_MAP.items()
            if cat == category
        ]
        queryset = queryset.filter(department__in=matching_depts)

    if department:
        queryset = queryset.filter(department__icontains=department)

    if year:
        queryset = queryset.filter(postgraduation_year=year)

    if organisation:
        # Matches both profile-level organization_name AND related EmploymentDetail
        queryset = queryset.filter(
            Q(organization_name__icontains=organisation) |
            Q(employments__organisation__icontains=organisation, employments__is_current=True)
        ).distinct()

    if qual_type:
        queryset = queryset.filter(qualifications__qual_type=qual_type).distinct()

    if exam:
        queryset = queryset.filter(exam_qualified=exam)

    if salary_min:
        queryset = queryset.filter(
            Q(present_salary__gte=salary_min) |
            Q(employments__present_salary__gte=salary_min, employments__is_current=True)
        ).distinct()

    if salary_max:
        queryset = queryset.filter(
            Q(present_salary__lte=salary_max) |
            Q(employments__present_salary__lte=salary_max, employments__is_current=True)
        ).distinct()

    page_obj = Paginator(queryset.order_by('full_name'), 12).get_page(request.GET.get('page'))

    return render(request, 'directory/search.html', {
        'page_obj': page_obj,
        'filters': request.GET,
        'departments': AlumniProfile.objects.exclude(department='')
                            .values_list('department', flat=True)
                            .distinct().order_by('department'),
        'years': AlumniProfile.objects.exclude(postgraduation_year__isnull=True)
                            .values_list('postgraduation_year', flat=True)
                            .distinct().order_by('-postgraduation_year'),
        'exam_choices': AlumniProfile.EXAM_CHOICES,
        'category_choices': sorted(set(AlumniProfile.DEPARTMENT_CATEGORY_MAP.values())),
    })


@login_required
def alumni_detail(request, pk):
    alumni = get_object_or_404(
        AlumniProfile.objects.select_related('user').prefetch_related(
            'employments', 'qualifications', 'exam_qualifications'
        ),
        pk=pk,
    )
    return render(request, 'directory/detail.html', {'alumni': alumni})
