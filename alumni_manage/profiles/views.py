import json
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.forms import inlineformset_factory
from django import forms
from django.utils import timezone
from .models import AlumniProfile, EmploymentDetail, Qualification, ExaminationQualification


class AlumniProfileForm(forms.ModelForm):
    class Meta:
        model = AlumniProfile
        fields = (
            'profile_picture',
            'full_name',
            'date_of_birth',
            'gender',
            'mobile_number',
            'present_address',
            'permanent_address',
            'department',
            'other_department',
            'programme_level',
            'course',
            'postgraduation_year',
            'exam_qualified',
            'other_exam',
            # Employment Information
            'current_occupation',
            'organization_name',
            'designation',
            'present_salary',
            'organization_location',
            # Department-Specific Optional Fields: Computing / IT
            'technical_skills',
            'programming_languages',
            'frameworks_technologies',
            'portfolio_url',
            'projects_certifications',
            # Arts / Humanities
            'subject_expertise',
            'teaching_experience',
            # Science & Shared Research
            'research_interests',
            'laboratory_skills',
            'publications',
            'research_projects',
            'research_profile_url',
            # Commerce / Management
            'business_skills',
            'financial_expertise',
            'management_experience',
            'professional_certifications',
            # Rural Development / Social Science
            'field_work_experience',
            'development_projects',
            'ngo_experience',
            'community_engagement',
            # Additional Details
            'about',
            'skills',
            'achievements',
            'linkedin_url',
            'github_url',
            # 'profile_visibility',
            # 'directory_consent',
        )
        widgets = {
            'profile_picture': forms.FileInput(attrs={'accept': 'image/*'}),
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'gender': forms.RadioSelect(choices=AlumniProfile.GENDER_CHOICES),
            'other_department': forms.TextInput(attrs={'placeholder': 'Type your department name'}),
            'other_exam': forms.TextInput(attrs={'placeholder': 'Type examination name (e.g., CTET, SSC)'}),
            'course': forms.Select(attrs={'id': 'id_course'}),
            'present_address': forms.Textarea(attrs={'rows': 2}),
            'permanent_address': forms.Textarea(attrs={'rows': 2}),
            'current_occupation': forms.TextInput(attrs={'placeholder': 'e.g., Software Engineer, Teacher, Researcher'}),
            'organization_name': forms.TextInput(attrs={'placeholder': 'Enter organization / company name'}),
            'designation': forms.TextInput(attrs={'placeholder': 'e.g., Senior Developer, Assistant Professor'}),
            'present_salary': forms.NumberInput(attrs={'placeholder': 'e.g., 50000', 'step': '0.01'}),
            'organization_location': forms.TextInput(attrs={'placeholder': 'e.g., Siliguri, West Bengal'}),
            # Department-Specific Widgets
            'technical_skills': forms.Textarea(attrs={'rows': 2, 'placeholder': 'e.g., Data Structures, REST APIs, Git'}),
            'programming_languages': forms.TextInput(attrs={'placeholder': 'e.g., Python, JavaScript, Java, C++'}),
            'frameworks_technologies': forms.TextInput(attrs={'placeholder': 'e.g., Django, React, PostgreSQL, Docker'}),
            'portfolio_url': forms.URLInput(attrs={'placeholder': 'https://yourportfolio.com'}),
            'projects_certifications': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Key projects or certifications'}),
            'subject_expertise': forms.TextInput(attrs={'placeholder': 'e.g., Modern Bengali Literature, Indian History'}),
            'teaching_experience': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Institutions, roles, years'}),
            'research_interests': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Areas of research focus'}),
            'laboratory_skills': forms.Textarea(attrs={'rows': 2, 'placeholder': 'e.g., PCR, Spectroscopy, Chromatography'}),
            'publications': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Papers, journals, or books'}),
            'research_projects': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Funded or academic research projects'}),
            'research_profile_url': forms.URLInput(attrs={'placeholder': 'https://scholar.google.com/...'}),
            'business_skills': forms.Textarea(attrs={'rows': 2, 'placeholder': 'e.g., Strategy, Marketing, Operations'}),
            'financial_expertise': forms.TextInput(attrs={'placeholder': 'e.g., Accounting, Auditing, Financial Modeling'}),
            'management_experience': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Teams or projects managed'}),
            'professional_certifications': forms.TextInput(attrs={'placeholder': 'e.g., CA, CFA, PMP, Six Sigma'}),
            'field_work_experience': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Field surveys, rural outreach'}),
            'development_projects': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Community or rural development initiatives'}),
            'ngo_experience': forms.Textarea(attrs={'rows': 2, 'placeholder': 'NGOs worked with and roles'}),
            'community_engagement': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Volunteering, workshops, awareness drives'}),
            # Additional Details
            'about': forms.Textarea(attrs={'rows': 3}),
            'skills': forms.Textarea(attrs={'rows': 2, 'placeholder': 'e.g., Python, Django, React, SQL'}),
            'achievements': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Awards, publications, or exam ranks'}),
            'linkedin_url': forms.URLInput(attrs={'placeholder': 'https://linkedin.com/in/your-profile'}),
            'github_url': forms.URLInput(attrs={'placeholder': 'https://github.com/username'}),
        }


@login_required
def view_profile(request):
    profile = AlumniProfile.objects.filter(user=request.user).first()
    if profile is None:
        return redirect('profile_edit')
    return render(request, 'profiles/view.html', {
        'profile': profile,
        'employments': profile.employments.all(),  # type: ignore
        'qualifications': profile.qualifications.all(),  # type: ignore
        'exam_qualifications': profile.exam_qualifications.all(),  # type: ignore
    })


@login_required
def edit_profile(request):
    profile = AlumniProfile.objects.filter(user=request.user).first()
    if profile is None:
        profile = AlumniProfile(
            user=request.user,
            full_name=request.user.get_full_name() or request.user.username,
            department='Other',
            postgraduation_year=timezone.now().year,
        )
        profile.save()

    EmploymentFormSet = inlineformset_factory(
        AlumniProfile, EmploymentDetail,
        fields=['organisation', 'designation', 'present_salary', 'is_current', 'start_date', 'end_date', 'description'],
        widgets={
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Responsibilities or key work done'}),
        },
        extra=1, can_delete=True
    )

    ExamFormSet = inlineformset_factory(
        AlumniProfile, ExaminationQualification,
        fields=['exam_name', 'subject', 'year', 'status'],
        widgets={
            'subject': forms.TextInput(attrs={'placeholder': 'e.g., Computer Science'}),
            'year': forms.NumberInput(attrs={'placeholder': 'e.g., 2026'}),
        },
        extra=1, can_delete=True
    )

    if request.method == 'POST':
        profile_form = AlumniProfileForm(request.POST, request.FILES, instance=profile)
        employment_formset = EmploymentFormSet(request.POST, instance=profile)
        exam_formset = ExamFormSet(request.POST, instance=profile)
        if (
            profile_form.is_valid()
            and employment_formset.is_valid()
            and exam_formset.is_valid()
        ):
            profile_form.save()
            employment_formset.save()
            exam_formset.save()
            return redirect('profile_view')
    else:
        profile_form = AlumniProfileForm(instance=profile)
        employment_formset = EmploymentFormSet(instance=profile)
        exam_formset = ExamFormSet(instance=profile)

    return render(request, 'profiles/edit.html', {
        'profile': profile_form,
        'profile_obj': profile,
        'employment_formset': employment_formset,
        'exam_formset': exam_formset,
        'dept_category_map_json': json.dumps(AlumniProfile.DEPARTMENT_CATEGORY_MAP),
    })
