from django.db import models
from django.conf import settings

class AlumniProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    full_name = models.CharField(max_length=200)
    department = models.CharField(max_length=100)  # Department
    graduation_year = models.IntegerField()
    phone = models.CharField(max_length=20, blank=True)
    present_address = models.TextField(blank=True)

    def __str__(self):
        return self.full_name

class EmploymentDetail(models.Model):
    profile = models.ForeignKey(AlumniProfile, on_delete=models.CASCADE, related_name='employments')
    organisation = models.CharField(max_length=300)
    designation = models.CharField(max_length=200)
    present_salary = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    is_current = models.BooleanField(default=True)
    start_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['-is_current', '-start_date']

class Qualification(models.Model):
    QUAL_TYPE_CHOICES = [
        ('highest', 'Highest Qualification'),
        ('net', 'NET'),
        ('set', 'SET'),
        ('gate', 'GATE'),
        ('other', 'Other'),
    ]
    profile = models.ForeignKey(AlumniProfile, on_delete=models.CASCADE, related_name='qualifications')
    qual_type = models.CharField(max_length=20, choices=QUAL_TYPE_CHOICES)
    name = models.CharField(max_length=200)  # e.g., "M.Sc. in Physics" or "NET (Assistant Professor)"
    year = models.IntegerField()
    institution = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ['-year']