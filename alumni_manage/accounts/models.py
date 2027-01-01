from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from datetime import timedelta
import random


class User(AbstractUser):
    email = models.EmailField(unique=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.email


class EmailOTP(models.Model):
    email = models.EmailField(db_index=True)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def is_expired(self):
        return timezone.now() > self.created_at + timedelta(minutes=10)

    @staticmethod
    def generate_otp(email):
        # Normalize email so lookups always match
        email = email.strip().lower()
        # Delete any previous OTPs for this email
        EmailOTP.objects.filter(email__iexact=email).delete()
        code = str(random.randint(100000, 999999))
        return EmailOTP.objects.create(email=email, code=code)

    def __str__(self):
        return f"{self.email} - {self.code}"
