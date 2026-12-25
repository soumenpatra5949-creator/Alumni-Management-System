from django.db.models import Q
from django.shortcuts import render
from profiles.models import AlumniProfile

def search_alumni(request):
    queryset = AlumniProfile.objects.select_related('user').prefetch_related('employments', 'qualifications')
    
    name = request.GET.get('name')
    department = request.GET.get('department')
    year = request.GET.get('year')
    organisation = request.GET.get('organisation')
    qual_type = request.GET.get('qual_type')
    
    if name:
        queryset = queryset.filter(
            Q(full_name__icontains=name) | Q(user__email__icontains=name)
        )
    if department:
        queryset = queryset.filter(department__icontains=department)
    if year:
        queryset = queryset.filter(graduation_year=year)
    if organisation:
        queryset = queryset.filter(employments__organisation__icontains=organisation).distinct()
    if qual_type:
        queryset = queryset.filter(qualifications__qual_type=qual_type).distinct()
    
    return render(request, 'directory/search.html', {
        'results': queryset,
        'filters': request.GET,
    })