import csv
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Avg, Q
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone
import json

from profiles.models import AlumniProfile, EmploymentDetail, Qualification


def _classify_org_type(name: str) -> str:
    """Classify organisation name into Government / Educational / NGO / Private."""
    if not name:
        return "Other"
    n = name.lower()
    if any(k in n for k in ['ngo', 'foundation', 'trust', 'charity', 'relief', 'mission']):
        return "NGO"
    if any(k in n for k in [
        'university', 'college', 'institute', 'school', 'academy',
        'iit', 'iiit', 'nit', 'iim', 'nbu', 'vidyalaya', 'mahavidyalaya'
    ]):
        return "Educational"
    if any(k in n for k in [
        'government', 'govt', 'public sector', 'psu', 'municipal',
        'police', 'railway', 'defence', 'ministry', 'department of'
    ]):
        return "Government"
    return "Private"


def _apply_filters(qs, request):
    department = request.GET.get('department', '').strip()
    year = request.GET.get('year', '').strip()
    programme = request.GET.get('programme', '').strip()
    emp_status = request.GET.get('employment_status', '').strip()
    org_type = request.GET.get('organisation_type', '').strip()
    verification = request.GET.get('verification_status', '').strip()

    if department:
        qs = qs.filter(department=department)

    if year:
        try:
            qs = qs.filter(postgraduation_year=int(year))
        except ValueError:
            pass

    if programme:
        qs = qs.filter(programme_level=programme)

    if emp_status:
        if emp_status == 'employed':
            qs = qs.filter(
                Q(employments__is_current=True) |
                Q(current_occupation__gt='', organization_name__gt='')
            ).distinct()
        elif emp_status == 'unemployed':
            qs = qs.filter(
                current_occupation='', organization_name=''
            ).exclude(employments__is_current=True).distinct()
        elif emp_status == 'higher_studies':
            qs = qs.filter(programme_level__in=['Research', 'PG']).distinct()
        elif emp_status == 'self_employed':
            qs = qs.filter(
                Q(current_occupation__icontains='self') |
                Q(current_occupation__icontains='freelance') |
                Q(current_occupation__icontains='founder')
            ).distinct()

    if org_type:
        all_profiles = qs.prefetch_related('employments')
        matched_ids = []
        for p in all_profiles:
            org_name = p.organization_name
            if not org_name:
                emp = p.employments.filter(is_current=True).first()
                if emp:
                    org_name = emp.organisation
            if _classify_org_type(org_name) == org_type:
                matched_ids.append(p.pk)
        qs = qs.filter(pk__in=matched_ids)

    if verification:
        if verification == 'verified':
            qs = qs.filter(user__is_active=True)
        elif verification == 'pending':
            qs = qs.filter(user__is_active=False)

    return qs


@staff_member_required
def report_dashboard(request):
    base_qs = _apply_filters(
        AlumniProfile.objects.select_related('user').prefetch_related(
            'employments', 'qualifications', 'exam_qualifications'
        ),
        request
    )

    # ---------------- KPI Row 1 ----------------
    total_alumni = base_qs.count()
    total_departments = base_qs.exclude(department='').values('department').distinct().count()
    total_organisations = EmploymentDetail.objects.filter(
        is_current=True, profile__in=base_qs
    ).exclude(organisation='').values('organisation').distinct().count()
    total_qualifications = Qualification.objects.filter(profile__in=base_qs).count()

    # ---------------- KPI Row 2 ----------------
    verified_alumni = base_qs.filter(user__is_active=True).count()
    pending_verification = total_alumni - verified_alumni

    employed_qs = base_qs.filter(
        Q(employments__is_current=True) |
        Q(current_occupation__gt='', organization_name__gt='')
    ).distinct()
    employed_alumni = employed_qs.count()

    higher_studies = base_qs.filter(
        programme_level__in=['Research', 'PG']
    ).distinct().count()

    # ---------------- Report 1: Department ----------------
    by_department = (
        base_qs.exclude(department='')
        .values('department')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    # ---------------- Report 2: Postgraduation Year ----------------
    by_year = (
        base_qs.exclude(postgraduation_year__isnull=True)
        .values('postgraduation_year')
        .annotate(count=Count('id'))
        .order_by('postgraduation_year')
    )

    # ---------------- Report 3: Top Organisations ----------------
    by_organisation = (
        EmploymentDetail.objects.filter(is_current=True, profile__in=base_qs)
        .exclude(organisation='')
        .values('organisation')
        .annotate(count=Count('id'))
        .order_by('-count')[:15]
    )

    # ---------------- Report 4: Avg Salary by Department ----------------
    avg_salary_by_dept = (
        EmploymentDetail.objects.filter(
            is_current=True,
            present_salary__isnull=False,
            profile__in=base_qs
        )
        .values('profile__department')
        .annotate(avg_salary=Avg('present_salary'), count=Count('id'))
        .order_by('-avg_salary')
    )

    # ---------------- Report 5: Qualification Types ----------------
    by_qualification = (
        Qualification.objects.filter(profile__in=base_qs)
        .values('qual_type')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    # ---------------- Report 6: Employment Status ----------------
    emp_labels = ['Employed', 'Higher Studies / PG', 'Not Currently Employed']
    emp_counts = [
        employed_alumni,
        higher_studies,
        max(total_alumni - employed_alumni, 0)
    ]

    # ---------------- Report 7: Registration / Batch Year Trends ----------------
    trend_rows = list(by_year)
    trend_labels = [str(r['postgraduation_year']) for r in trend_rows]
    trend_counts = [r['count'] for r in trend_rows]

    # ---------------- Report 8: Organisation Types (classified) ----------------
    org_type_counter = {"Government": 0, "Educational": 0, "Private": 0, "NGO": 0, "Other": 0}
    for p in base_qs.prefetch_related('employments'):
        name = p.organization_name
        if not name:
            emp = p.employments.filter(is_current=True).first()
            if emp:
                name = emp.organisation
        if name:
            org_type_counter[_classify_org_type(name)] += 1

    org_type_labels = [k for k, v in org_type_counter.items() if v > 0]
    org_type_counts = [v for v in org_type_counter.values() if v > 0]

    # ---------------- Filter dropdowns ----------------
    departments = (
        AlumniProfile.objects.exclude(department='')
        .values_list('department', flat=True).distinct().order_by('department')
    )
    years = (
        AlumniProfile.objects.exclude(postgraduation_year__isnull=True)
        .values_list('postgraduation_year', flat=True).distinct().order_by('-postgraduation_year')
    )

    # ---------------- Salary aggregate (privacy-safe) ----------------
    salary_agg = EmploymentDetail.objects.filter(
        is_current=True, present_salary__isnull=False, profile__in=base_qs
    ).aggregate(avg=Avg('present_salary'), count=Count('id'))
    avg_salary = salary_agg['avg'] or 0
    salaried_count = salary_agg['count']

    context = {
        # KPI 1
        'total_alumni': total_alumni,
        'total_departments': total_departments,
        'total_organisations': total_organisations,
        'total_qualifications': total_qualifications,
        # KPI 2
        'verified_alumni': verified_alumni,
        'pending_verification': pending_verification,
        'employed_alumni': employed_alumni,
        'higher_studies': higher_studies,
        # Salary
        'avg_salary': avg_salary,
        'salaried_count': salaried_count,

        # Querysets / Tables
        'by_department': by_department,
        'by_year': by_year,
        'by_organisation': by_organisation,
        'avg_salary_by_dept': avg_salary_by_dept,
        'by_qualification': by_qualification,

        # Charts JSON
        'dept_labels_json': json.dumps([r['department'] for r in by_department]),
        'dept_counts_json': json.dumps([r['count'] for r in by_department]),
        'year_labels_json': json.dumps(trend_labels),
        'year_counts_json': json.dumps(trend_counts),
        'org_labels_json': json.dumps([r['organisation'] for r in by_organisation]),
        'org_counts_json': json.dumps([r['count'] for r in by_organisation]),
        'qual_labels_json': json.dumps([(r['qual_type'] or 'other').upper() for r in by_qualification]),
        'qual_counts_json': json.dumps([r['count'] for r in by_qualification]),
        'emp_status_labels_json': json.dumps(emp_labels),
        'emp_status_counts_json': json.dumps(emp_counts),
        'trend_labels_json': json.dumps(trend_labels),
        'trend_counts_json': json.dumps(trend_counts),
        'org_type_labels_json': json.dumps(org_type_labels),
        'org_type_counts_json': json.dumps(org_type_counts),

        # Filter metadata
        'departments': departments,
        'years': years,
        'programme_choices': AlumniProfile.PROGRAMME_LEVEL_CHOICES,
        'employment_status_choices': [
            ('employed', 'Currently Employed'),
            ('unemployed', 'Not Currently Employed'),
            ('higher_studies', 'Higher Studies'),
            ('self_employed', 'Self-Employed'),
        ],
        'org_type_choices': [
            ('Government', 'Government'),
            ('Educational', 'Educational Institution'),
            ('Private', 'Private'),
            ('NGO', 'NGO'),
            ('Other', 'Other'),
        ],
        'verification_choices': [
            ('verified', 'Verified'),
            ('pending', 'Pending'),
        ],
        'filters': request.GET,
    }
    return render(request, 'reports/dashboard.html', context)


@staff_member_required
def export_csv(request):
    base_qs = _apply_filters(
        AlumniProfile.objects.select_related('user').prefetch_related('employments'),
        request
    )
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="nbu_alumni_report.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Full Name', 'Email', 'Department', 'Programme Level',
        'Postgraduation Year', 'Current Occupation', 'Organisation',
        'Designation', 'Exam Qualified', 'Present Salary', 'Active'
    ])

    for a in base_qs:
        emp = a.employments.filter(is_current=True).first()
        writer.writerow([
            a.full_name,
            a.user.email if a.user_id else '',
            a.department or '',
            a.get_programme_level_display() if a.programme_level else '',
            a.postgraduation_year or '',
            a.current_occupation or '',
            emp.organisation if emp else (a.organization_name or ''),
            emp.designation if emp else (a.designation or ''),
            a.exam_qualified or '',
            emp.present_salary if emp and emp.present_salary else (a.present_salary or ''),
            'Yes' if a.user.is_active else 'No',
        ])
    return response


@staff_member_required
def export_pdf(request):
    base_qs = _apply_filters(
        AlumniProfile.objects.select_related('user').prefetch_related('employments'),
        request
    )
    context = {
        'alumni_list': base_qs,
        'generated_at': timezone.now(),
        'filters': request.GET,
        'total': base_qs.count(),
    }
    return render(request, 'reports/print_report.html', context)
