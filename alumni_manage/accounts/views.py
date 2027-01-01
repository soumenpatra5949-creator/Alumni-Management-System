from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, get_user_model
from django.core.mail import send_mail
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect
import smtplib

from profiles.models import AlumniProfile
from .forms import AlumniRegistrationForm
from .models import EmailOTP

User = get_user_model()


@require_POST
@csrf_protect
def send_otp(request):
    email = (request.POST.get("email") or "").strip().lower()

    if not email:
        return JsonResponse({"success": False, "message": "Please enter your email first."})

    # Basic format sanity check
    if "@" not in email or "." not in email.split("@")[-1]:
        return JsonResponse({"success": False, "message": "Please enter a valid email address."})

    # Block if email already registered (alumni, admin, user)
    existing_user = User.objects.filter(email__iexact=email).first()
    if existing_user:
        if existing_user.is_staff or existing_user.is_superuser:
            return JsonResponse({"success": False, "message": "This is an admin account. Use the admin login."})
        return JsonResponse({"success": False, "message": "This email is already registered. Please log in."})

    if not settings.EMAIL_HOST_USER or not settings.EMAIL_HOST_PASSWORD:
        return JsonResponse({"success": False, "message": "Email service not configured in .env."})

    # Throttle: prevent spam — one code per 60 seconds per email
    latest = EmailOTP.objects.filter(email__iexact=email).order_by('-created_at').first()
    if latest:
        from django.utils import timezone
        from datetime import timedelta
        if timezone.now() - latest.created_at < timedelta(seconds=60):
            wait = 60 - int((timezone.now() - latest.created_at).total_seconds())
            return JsonResponse({"success": False, "message": f"Please wait {wait}s before requesting a new code."})

    otp = EmailOTP.generate_otp(email)

    try:
        send_mail(
            subject="NBU Alumni - Verification Code",
            message=(
                f"Hello,\n\n"
                f"Your verification code is: {otp.code}\n\n"
                f"This code is valid for 10 minutes and can only be used once.\n\n"
                f"Regards,\nUniversity of North Bengal Alumni Portal"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
        )
        return JsonResponse({"success": True, "message": "Code sent to your email!"})

    except smtplib.SMTPAuthenticationError:
        return JsonResponse({"success": False, "message": "Gmail authentication failed. Check your App Password."})
    except smtplib.SMTPConnectError:
        return JsonResponse({"success": False, "message": "Could not connect to Gmail SMTP server."})
    except smtplib.SMTPServerDisconnected:
        return JsonResponse({"success": False, "message": "SMTP connection closed. Try port 465 with EMAIL_USE_SSL = True."})
    except Exception as e:
        return JsonResponse({"success": False, "message": f"Failed to send email: {str(e)}"})


def register(request):
    if request.method == 'POST':
        form = AlumniRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, "Account created successfully! Welcome to NBU Alumni.")
            return redirect('directory_search')
    else:
        form = AlumniRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


def home(request):
    total_alumni = AlumniProfile.objects.count()
    total_departments = AlumniProfile.objects.values('department').distinct().count()
    total_orgs = AlumniProfile.objects.exclude(
        organization_name=''
    ).values('organization_name').distinct().count()
    total_exams = AlumniProfile.objects.exclude(
        exam_qualified=''
    ).exclude(exam_qualified='None').count()

    CATEGORY_CARDS = [
        {'key': 'Science', 'name': 'Science', 'icon': 'bi-lightbulb', 'desc': '', 'subjects': 'Physics, Chemistry, Botany, Zoology, Mathematics, Microbiology, Tea Science'},
        {'key': 'Humanities', 'name': 'Humanities & Arts', 'icon': 'bi-palette', 'desc': 'Languages, Social Sciences, Law & Culture', 'subjects': 'English, Bengali, History, Education, Political Science, Law, Sociology, Mass Comm.'},
        {'key': 'Commerce', 'name': 'Commerce & Management', 'icon': 'bi-graph-up-arrow', 'desc': 'Commerce, Economics & Management Studies', 'subjects': 'Commerce, Management, Economics'},
        {'key': 'Computing', 'name': 'Computing & IT', 'icon': 'bi-cpu', 'desc': 'Computer Science & Bioinformatics', 'subjects': 'Computer Science & Tech., Bioinformatics'},
        {'key': 'Rural Development', 'name': 'Rural Development & Anthropology', 'icon': 'bi-tree', 'desc': 'Rural Development & Anthropological Studies', 'subjects': 'Rural Development, Anthropology'},
        {'key': 'Other', 'name': 'Other & General Departments', 'icon': 'bi-building', 'desc': 'Other departments, centres & general streams', 'subjects': 'Other departments, centres, and unspecified streams'},
    ]

    all_profiles = AlumniProfile.objects.only('department')
    category_counts = {}
    for p in all_profiles:
        cat = p.department_category or 'Other'
        category_counts[cat] = category_counts.get(cat, 0) + 1

    for card in CATEGORY_CARDS:
        card['count'] = category_counts.get(card['key'], 0)

    recent_alumni = AlumniProfile.objects.select_related('user').order_by('-id')[:4]

    context = {
        'total_alumni': total_alumni,
        'total_departments': total_departments,
        'total_orgs': total_orgs,
        'total_exams': total_exams,
        'categories': CATEGORY_CARDS,
        'recent_alumni': recent_alumni,
    }
    return render(request, 'home.html', context)
