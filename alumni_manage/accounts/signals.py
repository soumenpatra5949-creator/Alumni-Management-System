from allauth.socialaccount.signals import pre_social_login, social_account_added
from django.dispatch import receiver

from profiles.models import AlumniProfile


def _sync_profile_from_social(user, sociallogin):
    if not user.pk:
        return

    data = sociallogin.account.extra_data or {}
    full_name = data.get('name') or user.get_full_name() or user.username
    email = data.get('email') or user.email

    profile, created = AlumniProfile.objects.get_or_create(
        user=user,
        defaults={
            'full_name': full_name,
            'department': 'Not specified',
            'graduation_year': 0,
        },
    )
    if not created and not profile.full_name:
        profile.full_name = full_name
        profile.save(update_fields=['full_name'])

    if email and user.email != email:
        user.email = email
        user.save(update_fields=['email'])


@receiver(social_account_added)
def handle_social_account_added(request, sociallogin, **kwargs):
    _sync_profile_from_social(sociallogin.user, sociallogin)


@receiver(pre_social_login)
def handle_existing_social_login(request, sociallogin, **kwargs):
    if sociallogin.account:
        _sync_profile_from_social(sociallogin.user, sociallogin)
