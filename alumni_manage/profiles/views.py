from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.forms import inlineformset_factory
from django import forms
from django.utils import timezone
from .models import AlumniProfile, EmploymentDetail, Qualification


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
            # Professional Details
            'professional_status',
            'experience',
            'headline',
            'employment_type',
            'industry',
            'work_location',
            'company_website',
            'current_course',
            'current_institution',
            'completion_year',
            'preferred_role',
            'preferred_industry',
            'preferred_location',
            'work_preference',
            # Additional Details & Privacy
            'about',
            'skills',
            'achievements',
            'linkedin_url',
            'github_url',
            'portfolio_url',
            'profile_visibility',
            'directory_consent',
        )
        widgets = {
            'profile_picture': forms.FileInput(attrs={'accept': 'image/*'}),
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'gender': forms.RadioSelect(choices=AlumniProfile.GENDER_CHOICES),
            'other_department': forms.TextInput(attrs={'placeholder': 'Type your department name'}),
            'course': forms.Select(attrs={'id': 'id_course'}),
            'present_address': forms.Textarea(attrs={'rows': 2}),
            'permanent_address': forms.Textarea(attrs={'rows': 2}),
            'headline': forms.TextInput(attrs={'placeholder': 'e.g., Software Developer | Python | Django | SQL'}),
            'work_location': forms.TextInput(attrs={'placeholder': 'City, State, Country'}),
            'company_website': forms.URLInput(attrs={'placeholder': 'https://example.com'}),
            'current_course': forms.TextInput(attrs={'placeholder': 'e.g., MCA, Ph.D.'}),
            'current_institution': forms.TextInput(attrs={'placeholder': 'University / College name'}),
            'completion_year': forms.NumberInput(attrs={'placeholder': 'e.g., 2027'}),
            'preferred_role': forms.TextInput(attrs={'placeholder': 'e.g., Web Developer'}),
            'preferred_industry': forms.TextInput(attrs={'placeholder': 'e.g., Information Technology'}),
            'preferred_location': forms.TextInput(attrs={'placeholder': 'e.g., Kolkata, Bengaluru'}),
            'about': forms.Textarea(attrs={'rows': 3}),
            'skills': forms.Textarea(attrs={'rows': 2, 'placeholder': 'e.g., Python, Django, React, SQL'}),
            'achievements': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Awards, publications, or exam ranks'}),
            'linkedin_url': forms.URLInput(attrs={'placeholder': 'https://linkedin.com/in/your-profile'}),
            'github_url': forms.URLInput(attrs={'placeholder': 'https://github.com/username'}),
            'portfolio_url': forms.URLInput(attrs={'placeholder': 'https://yourportfolio.com'}),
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
    QualificationFormSet = inlineformset_factory(
        AlumniProfile, Qualification,
        fields=['qual_type', 'name', 'year', 'institution'],
        extra=1, can_delete=True
    )

    if request.method == 'POST':
        profile_form = AlumniProfileForm(request.POST, request.FILES, instance=profile)
        employment_formset = EmploymentFormSet(request.POST, instance=profile)
        qualification_formset = QualificationFormSet(request.POST, instance=profile)
        if (
            profile_form.is_valid()
            and employment_formset.is_valid()
            and qualification_formset.is_valid()
        ):
            profile_form.save()
            employment_formset.save()
            qualification_formset.save()
            return redirect('profile_view')
    else:
        profile_form = AlumniProfileForm(instance=profile)
        employment_formset = EmploymentFormSet(instance=profile)
        qualification_formset = QualificationFormSet(instance=profile)

    return render(request, 'profiles/edit.html', {
        'profile': profile_form,
        'profile_obj': profile,
        'employment_formset': employment_formset,
        'qualification_formset': qualification_formset,
    })
