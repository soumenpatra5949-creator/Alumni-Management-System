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
            'department',
            'postgraduation_year',
            'mobile_number',
            'present_address',
        )


@login_required
def edit_profile(request):
    profile = AlumniProfile.objects.filter(user=request.user).first()
    if profile is None:
        profile = AlumniProfile(
            user=request.user,
            full_name=request.user.get_full_name() or request.user.username,
            department='Not specified',
            postgraduation_year=timezone.now().year,
        )
        profile.save()

    EmploymentFormSet = inlineformset_factory(
        AlumniProfile, EmploymentDetail,
        fields=['organisation', 'designation', 'present_salary', 'is_current', 'start_date'],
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
            return redirect('profile_edit')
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
