from django.db import models
from django.conf import settings


class AlumniProfile(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]

    PROGRAMME_LEVEL_CHOICES = [
        ('UG', 'Undergraduate (UG)'),
        ('PG', 'Postgraduate (PG)'),
        ('Diploma', 'Diploma and Certificate'),
        ('Research', 'Research (Ph.D.)'),
        ('CDOE', 'Distance Education (CDOE)'),
    ]

    STATUS_CHOICES = [
        ('Employed', 'Employed'),
        ('Self-employed', 'Self-employed / Freelancer'),
        ('Business Owner', 'Business Owner / Entrepreneur'),
        ('Government Employee', 'Government Employee'),
        ('Higher Studies', 'Pursuing Higher Studies'),
        ('Student', 'Student'),
        ('Seeking Opportunities', 'Seeking Opportunities'),
        ('Not Working', 'Not Currently Working'),
    ]

    EXPERIENCE_CHOICES = [
        ('Fresher', 'Fresher'),
        ('0-1 Year', '0–1 Year'),
        ('1-3 Years', '1–3 Years'),
        ('3-5 Years', '3–5 Years'),
        ('5-10 Years', '5–10 Years'),
        ('10+ Years', '10+ Years'),
    ]

    EMPLOYMENT_TYPE_CHOICES = [
        ('Full-time', 'Full-time'),
        ('Part-time', 'Part-time'),
        ('Internship', 'Internship'),
        ('Contract', 'Contract'),
        ('Freelance', 'Freelance'),
        ('Self-employed', 'Self-employed'),
    ]

    INDUSTRY_CHOICES = [
        ('IT / Software Development', 'IT / Software Development'),
        ('Education', 'Education'),
        ('Banking and Finance', 'Banking and Finance'),
        ('Healthcare', 'Healthcare'),
        ('Government', 'Government'),
        ('Agriculture', 'Agriculture'),
        ('Research', 'Research'),
        ('Business and Management', 'Business and Management'),
        ('Media and Communication', 'Media and Communication'),
        ('Manufacturing', 'Manufacturing'),
        ('Telecommunication', 'Telecommunication'),
        ('Tourism and Hospitality', 'Tourism and Hospitality'),
        ('Other', 'Other'),
    ]

    DEPARTMENT_CHOICES = [
        ('Department of Anthropology', 'Department of Anthropology'),
        ('Department of Bengali', 'Department of Bengali'),
        ('Department of Bioinformatics', 'Department of Bioinformatics'),
        ('Department of Bio-Technology', 'Department of Bio-Technology'),
        ('Department of Botany', 'Department of Botany'),
        ('Department of Chemistry', 'Department of Chemistry'),
        ('Department of Commerce', 'Department of Commerce'),
        ('Department of Computer Science and Technology', 'Department of Computer Science and Technology'),
        ('Department of Economics', 'Department of Economics'),
        ('Department of Education', 'Department of Education'),
        ('Department of English', 'Department of English'),
        ('Department of Food Technology', 'Department of Food Technology'),
        ('Department of Geography and Applied Geography', 'Department of Geography and Applied Geography'),
        ('Department of Geology', 'Department of Geology'),
        ('Department of Hindi', 'Department of Hindi'),
        ('Department of History', 'Department of History'),
        ('Department of Law', 'Department of Law'),
        ('Department of Library and Information Science', 'Department of Library and Information Science'),
        ('Department of Management', 'Department of Management'),
        ('Department of Mass Communication', 'Department of Mass Communication'),
        ('Department of Mathematics', 'Department of Mathematics'),
        ('Department of Microbiology', 'Department of Microbiology'),
        ('Department of Nepali', 'Department of Nepali'),
        ('Department of Pharmaceutical Technology', 'Department of Pharmaceutical Technology'),
        ('Department of Philosophy', 'Department of Philosophy'),
        ('Department of Physics', 'Department of Physics'),
        ('Department of Political Science', 'Department of Political Science'),
        ('Department of Rural Development', 'Department of Rural Development'),
        ('Department of Sanskrit', 'Department of Sanskrit'),
        ('Department of Sociology', 'Department of Sociology'),
        ('Department of Tea Science', 'Department of Tea Science'),
        ("Department of Women's Studies", "Department of Women's Studies"),
        ('Department of Zoology', 'Department of Zoology'),
        ('Centre for Himalayan Studies', 'Centre for Himalayan Studies'),
        ('Other', 'Other'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    full_name = models.CharField(max_length=200)
    date_of_birth = models.DateField(null=True, blank=True, verbose_name='Date of Birth')
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True, verbose_name='Gender')
    mobile_number = models.CharField(max_length=15, blank=True, verbose_name='Mobile Number')
    present_address = models.TextField(blank=True, verbose_name='Present Address')
    permanent_address = models.TextField(blank=True, verbose_name='Permanent Address')

    # Academic Details
    department = models.CharField(max_length=100, choices=DEPARTMENT_CHOICES)
    other_department = models.CharField(max_length=150, blank=True, verbose_name='Other Department Name')
    programme_level = models.CharField(
        max_length=20,
        choices=PROGRAMME_LEVEL_CHOICES,
        blank=True,
        verbose_name='Programme Level',
    )
    course = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Course / Degree',
    )
    postgraduation_year = models.IntegerField(verbose_name='Postgraduation Year')

    # Professional Details
    professional_status = models.CharField(
        max_length=30, choices=STATUS_CHOICES, blank=True, verbose_name='Current Professional Status'
    )
    experience = models.CharField(
        max_length=20, choices=EXPERIENCE_CHOICES, blank=True, verbose_name='Work Experience'
    )
    headline = models.CharField(max_length=150, blank=True, verbose_name='Professional Headline')

    # Current Employment (shown when Employed / Self-employed / Business Owner / Government)
    employment_type = models.CharField(max_length=30, choices=EMPLOYMENT_TYPE_CHOICES, blank=True)
    industry = models.CharField(max_length=50, choices=INDUSTRY_CHOICES, blank=True)
    work_location = models.CharField(max_length=150, blank=True)
    company_website = models.URLField(blank=True)

    # Higher Studies (shown when Student / Higher Studies)
    current_course = models.CharField(max_length=150, blank=True)
    current_institution = models.CharField(max_length=200, blank=True)
    completion_year = models.IntegerField(null=True, blank=True)

    # Career Preferences (shown when Seeking Opportunities)
    preferred_role = models.CharField(max_length=150, blank=True)
    preferred_industry = models.CharField(max_length=150, blank=True)
    preferred_location = models.CharField(max_length=150, blank=True)
    work_preference = models.CharField(
        max_length=20,
        choices=[('On-site', 'On-site'), ('Remote', 'Remote'), ('Hybrid', 'Hybrid'), ('Any', 'Any')],
        blank=True,
    )

    # Additional Details & Links
    about = models.TextField(blank=True, verbose_name='About')
    skills = models.TextField(blank=True, verbose_name='Skills')
    achievements = models.TextField(blank=True, verbose_name='Achievements')
    linkedin_url = models.URLField(blank=True, verbose_name='LinkedIn Profile URL')
    github_url = models.URLField(blank=True, verbose_name='GitHub Profile URL')
    portfolio_url = models.URLField(blank=True, verbose_name='Personal Portfolio URL')
    profile_visibility = models.CharField(
        max_length=20,
        choices=[('Public', 'Public'), ('Alumni Only', 'Alumni Only'), ('Private', 'Private')],
        default='Alumni Only',
    )
    directory_consent = models.BooleanField(default=True)

    def __str__(self):
        return self.full_name


class EmploymentDetail(models.Model):
    profile = models.ForeignKey(AlumniProfile, on_delete=models.CASCADE, related_name='employments')
    organisation = models.CharField(max_length=300)
    designation = models.CharField(max_length=200)
    present_salary = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    is_current = models.BooleanField(default=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)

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
    name = models.CharField(max_length=200)
    year = models.IntegerField()
    institution = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ['-year']
