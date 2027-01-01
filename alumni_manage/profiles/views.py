import json

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.forms import BaseInlineFormSet, inlineformset_factory
from django.shortcuts import redirect, render

from .models import AlumniProfile, EmploymentDetail, ExaminationQualification

DOMAIN_HIGHLIGHT_FIELDS = {
    'Computing': [
        ('Programming Languages', 'programming_languages'),
        ('Frameworks & Technologies', 'frameworks_technologies'),
        ('Technical Skills', 'technical_skills'),
        ('Projects & Certifications', 'projects_certifications'),
    ],
    'Humanities': [
        ('Subject Expertise', 'subject_expertise'),
        ('Teaching Experience', 'teaching_experience'),
        ('Research Interests', 'research_interests'),
        ('Publications', 'publications'),
    ],
    'Science': [
        ('Research Interests', 'research_interests'),
        ('Laboratory Skills', 'laboratory_skills'),
        ('Research Projects', 'research_projects'),
        ('Research Publications', 'publications'),
    ],
    'Commerce': [
        ('Business Skills', 'business_skills'),
        ('Financial Expertise', 'financial_expertise'),
        ('Professional Certifications', 'professional_certifications'),
        ('Management Experience', 'management_experience'),
    ],
    'Rural Development': [
        ('Field Work Experience', 'field_work_experience'),
        ('Development Projects', 'development_projects'),
        ('NGO Experience', 'ngo_experience'),
        ('Community Engagement', 'community_engagement'),
        ('Research Publications', 'publications'),
    ],
}


class OptionalInlineFormSet(BaseInlineFormSet):
    """Make all inline formset fields optional and drop completely blank new rows."""

    def add_fields(self, form, index):
        super().add_fields(form, index)
        for field in form.fields.values():
            field.required = False

    def _should_delete_form(self, form):
        if super()._should_delete_form(form): # type: ignore
            return True
        return not form.instance.pk and not form.has_changed()

    def clean(self):
        super().clean()
        for form in self.forms:
            if not hasattr(form, 'cleaned_data') or form.cleaned_data.get('DELETE'):
                continue
            has_data = any(
                val not in (None, '', False)
                for key, val in form.cleaned_data.items()
                if key not in ('id', self.fk.name, 'DELETE')
            )
            if not form.instance.pk and not has_data:
                form.cleaned_data['DELETE'] = True


class AlumniProfileForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.required = False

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
            'current_occupation',
            'organization_name',
            'designation',
            'present_salary',
            'organization_location',
            'technical_skills',
            'programming_languages',
            'frameworks_technologies',
            'portfolio_url',
            'projects_certifications',
            'subject_expertise',
            'teaching_experience',
            'research_interests',
            'laboratory_skills',
            'publications',
            'research_projects',
            'research_profile_url',
            'business_skills',
            'financial_expertise',
            'management_experience',
            'professional_certifications',
            'field_work_experience',
            'development_projects',
            'ngo_experience',
            'community_engagement',
            'about',
            'skills',
            'achievements',
            'linkedin_url',
            'github_url',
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
            'about': forms.Textarea(attrs={'rows': 3}),
            'skills': forms.Textarea(attrs={'rows': 2, 'placeholder': 'e.g., Python, Django, React, SQL'}),
            'achievements': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Awards, publications, or exam ranks'}),
            'linkedin_url': forms.URLInput(attrs={'placeholder': 'https://linkedin.com/in/your-profile'}),
            'github_url': forms.URLInput(attrs={'placeholder': 'https://github.com/username'}),
        }


EmploymentFormSet = inlineformset_factory(
    AlumniProfile,
    EmploymentDetail,
    formset=OptionalInlineFormSet,
    fields=['organisation', 'designation', 'present_salary', 'is_current', 'start_date', 'end_date', 'description'],
    widgets={
        'start_date': forms.DateInput(attrs={'type': 'date'}),
        'end_date': forms.DateInput(attrs={'type': 'date'}),
        'description': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Responsibilities or key work done'}),
    },
    extra=0,
    can_delete=True,
)

ExamFormSet = inlineformset_factory(
    AlumniProfile,
    ExaminationQualification,
    formset=OptionalInlineFormSet,
    fields=['exam_name', 'subject', 'year', 'status'],
    widgets={
        'subject': forms.TextInput(attrs={'placeholder': 'e.g., Computer Science'}),
        'year': forms.NumberInput(attrs={'placeholder': 'e.g., 2026'}),
    },
    extra=0,
    can_delete=True,
)


def _build_domain_highlights(profile):
    attrs = DOMAIN_HIGHLIGHT_FIELDS.get(profile.department_category, [])
    return [
        {'label': label, 'value': value}
        for label, attr in attrs
        if (value := getattr(profile, attr, ''))
    ]


def _save_formset(formset, profile, defaults):
    for form in formset:
        if not hasattr(form, 'cleaned_data'):
            continue
        if not form.has_changed() and not form.instance.pk:
            continue
        if form.cleaned_data.get('DELETE'):
            if form.instance.pk:
                form.instance.delete()
            continue
        obj = form.save(commit=False)
        obj.profile = profile
        for field_name, fallback in defaults.items():
            if not getattr(obj, field_name):
                setattr(obj, field_name, fallback)
        obj.save()


@login_required
def view_profile(request):
    profile = AlumniProfile.objects.filter(user=request.user).first()
    if profile is None:
        return redirect('profile_edit')
    return render(request, 'profiles/view.html', {
        'profile': profile,
        'employments': profile.employments.all(), # type: ignore
        'qualifications': profile.qualifications.all(), # type: ignore
        'exam_qualifications': profile.exam_qualifications.all(), # type: ignore
        'domain_highlights': _build_domain_highlights(profile),
    })


@login_required
def edit_profile(request):
    profile = AlumniProfile.objects.filter(user=request.user).first()
    if profile is None:
        profile = AlumniProfile.objects.create(
            user=request.user,
            full_name=request.user.get_full_name() or request.user.username,
            department='Other',
            postgraduation_year=None,
        )

    if request.method == 'POST':
        profile_form = AlumniProfileForm(request.POST, request.FILES, instance=profile)
        employment_formset = EmploymentFormSet(request.POST, instance=profile, prefix='employments')
        exam_formset = ExamFormSet(request.POST, instance=profile, prefix='exam_qualifications')

        if profile_form.is_valid() and employment_formset.is_valid() and exam_formset.is_valid():
            with transaction.atomic():
                saved_profile = profile_form.save(commit=False)
                saved_profile.full_name = (
                    saved_profile.full_name
                    or request.user.get_full_name()
                    or request.user.username
                    or 'Alumni'
                )
                saved_profile.department = saved_profile.department or 'Other'
                saved_profile.save()
                profile_form.save_m2m()

                _save_formset(
                    employment_formset,
                    saved_profile,
                    {'organisation': 'Not specified', 'designation': 'Not specified'},
                )
                _save_formset(
                    exam_formset,
                    saved_profile,
                    {'exam_name': 'Other', 'status': 'Qualified'},
                )

            messages.success(request, 'Save Successfully')
            return redirect('profile_view')

        messages.error(request, 'Please fix the highlighted errors below before saving.')
    else:
        profile_form = AlumniProfileForm(instance=profile)
        employment_formset = EmploymentFormSet(instance=profile, prefix='employments')
        exam_formset = ExamFormSet(instance=profile, prefix='exam_qualifications')

    return render(request, 'profiles/edit.html', {
        'profile': profile_form,
        'profile_obj': profile,
        'employment_formset': employment_formset,
        'exam_formset': exam_formset,
        'dept_category_map_json': json.dumps(AlumniProfile.DEPARTMENT_CATEGORY_MAP),
    })
