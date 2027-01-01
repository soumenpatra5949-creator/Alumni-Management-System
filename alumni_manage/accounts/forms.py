from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, EmailOTP


class AlumniRegistrationForm(UserCreationForm):
    full_name = forms.CharField(
        max_length=200,
        label="Full Name",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g. Rahul Sharma',
        })
    )
    email = forms.EmailField(
        label="Email Address",
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'you@example.com',
            'id': 'id_email',
        })
    )
    code = forms.CharField(
        label="Verification Code",
        max_length=6,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter 6-digit code',
            'id': 'id_code',
            'autocomplete': 'one-time-code',
        })
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('full_name', 'email', 'username')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Choose a username',
                'id': 'id_username',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Create a password',
            'id': 'id_password1',
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirm password',
            'id': 'id_password2',
        })

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("This username is already taken.")
        return username

    def clean_code(self):
        code = self.cleaned_data['code'].strip()
        if not code.isdigit() or len(code) != 6:
            raise forms.ValidationError("Enter the 6-digit code sent to your email.")
        return code

    def clean(self):
        cleaned = super().clean()
        email = cleaned.get('email')
        code = cleaned.get('code')

        if not email or not code:
            return cleaned

        otp = EmailOTP.objects.filter(
            email__iexact=email,
            code=code,
            is_verified=False,
        ).order_by('-created_at').first()

        if not otp:
            self.add_error('code', "Invalid or already used verification code.")
            return cleaned

        if otp.is_expired():
            self.add_error('code', "Verification code has expired. Please request a new one.")
            return cleaned

        # Attach the verified OTP object so save() can mark exactly this one
        cleaned['_otp_obj'] = otp
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email'].strip().lower()
        user.first_name = self.cleaned_data['full_name']

        if commit:
            user.save()
            # Mark ONLY the verified OTP as used, then delete all OTPs for this email
            otp = self.cleaned_data.get('_otp_obj')
            if otp:
                EmailOTP.objects.filter(pk=otp.pk).update(is_verified=True)
            EmailOTP.objects.filter(email__iexact=self.cleaned_data['email']).delete()

        return user
