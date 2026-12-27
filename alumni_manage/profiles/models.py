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

    EXAM_CHOICES = [
        ('NET', 'NET'),
        ('SET', 'SET'),
        ('GATE', 'GATE'),
        ('WBCS', 'WBCS'),
        ('UPSC', 'UPSC'),
        ('None', 'None'),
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

    DEPARTMENT_CATEGORY_MAP = {
        # Computing / IT
        'Department of Computer Science and Technology': 'Computing',
        'Department of Bioinformatics': 'Computing',
        # Science
        'Department of Bio-Technology': 'Science',
        'Department of Botany': 'Science',
        'Department of Chemistry': 'Science',
        'Department of Food Technology': 'Science',
        'Department of Geography and Applied Geography': 'Science',
        'Department of Geology': 'Science',
        'Department of Mathematics': 'Science',
        'Department of Microbiology': 'Science',
        'Department of Pharmaceutical Technology': 'Science',
        'Department of Physics': 'Science',
        'Department of Tea Science': 'Science',
        'Department of Zoology': 'Science',
        # Humanities / Arts
        'Department of Bengali': 'Humanities',
        'Department of Education': 'Humanities',
        'Department of English': 'Humanities',
        'Department of Hindi': 'Humanities',
        'Department of History': 'Humanities',
        'Department of Law': 'Humanities',
        'Department of Library and Information Science': 'Humanities',
        'Department of Mass Communication': 'Humanities',
        'Department of Nepali': 'Humanities',
        'Department of Philosophy': 'Humanities',
        'Department of Political Science': 'Humanities',
        'Department of Sanskrit': 'Humanities',
        'Department of Sociology': 'Humanities',
        "Department of Women's Studies": 'Humanities',
        'Centre for Himalayan Studies': 'Humanities',
        # Commerce / Management
        'Department of Commerce': 'Commerce',
        'Department of Management': 'Commerce',
        'Department of Economics': 'Commerce',
        # Rural Development / Social Science
        'Department of Rural Development': 'Rural Development',
        'Department of Anthropology': 'Rural Development',
        'Other': 'Other',
    }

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
    exam_qualified = models.CharField(
        max_length=50,
        choices=EXAM_CHOICES,
        blank=True,
        verbose_name='Other Examination Qualified',
    )
    other_exam = models.CharField(
        max_length=150,
        blank=True,
        verbose_name='Other Examination Name',
    )

    # Employment Information
    current_occupation = models.CharField(
        max_length=150, blank=True, verbose_name='Current Occupation'
    )
    organization_name = models.CharField(
        max_length=250, blank=True, verbose_name='Organization Name'
    )
    designation = models.CharField(
        max_length=200, blank=True, verbose_name='Designation'
    )
    present_salary = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True, verbose_name='Present Salary'
    )
    organization_location = models.CharField(
        max_length=200, blank=True, verbose_name='Organization Location'
    )

    # --- Department-Specific Optional Fields ---

    # Computing / IT
    technical_skills = models.TextField(blank=True, verbose_name='Technical Skills')
    programming_languages = models.TextField(blank=True, verbose_name='Programming Languages')
    frameworks_technologies = models.TextField(blank=True, verbose_name='Frameworks and Technologies')
    portfolio_url = models.URLField(blank=True, verbose_name='Personal Portfolio URL')
    projects_certifications = models.TextField(blank=True, verbose_name='Projects and Certifications')

    # Arts / Humanities
    subject_expertise = models.TextField(blank=True, verbose_name='Subject Expertise')
    teaching_experience = models.TextField(blank=True, verbose_name='Teaching Experience')

    # Science (also shares research_interests & publications)
    research_interests = models.TextField(blank=True, verbose_name='Research Interests')
    laboratory_skills = models.TextField(blank=True, verbose_name='Laboratory Skills')
    publications = models.TextField(blank=True, verbose_name='Publications / Research Publications')
    research_projects = models.TextField(blank=True, verbose_name='Research Projects')
    research_profile_url = models.URLField(blank=True, verbose_name='Research Profile URL (Google Scholar / ORCID)')

    # Commerce / Management
    business_skills = models.TextField(blank=True, verbose_name='Business Skills')
    financial_expertise = models.TextField(blank=True, verbose_name='Financial Expertise')
    management_experience = models.TextField(blank=True, verbose_name='Management Experience')
    professional_certifications = models.TextField(blank=True, verbose_name='Professional Certifications')

    # Rural Development / Social Science
    field_work_experience = models.TextField(blank=True, verbose_name='Field Work Experience')
    development_projects = models.TextField(blank=True, verbose_name='Development Projects')
    ngo_experience = models.TextField(blank=True, verbose_name='NGO Experience')
    community_engagement = models.TextField(blank=True, verbose_name='Community Engagement')

    # Additional Details & Links
    about = models.TextField(blank=True, verbose_name='About')
    skills = models.TextField(blank=True, verbose_name='Skills')
    achievements = models.TextField(blank=True, verbose_name='Achievements')
    linkedin_url = models.URLField(blank=True, verbose_name='LinkedIn Profile URL')
    github_url = models.URLField(blank=True, verbose_name='GitHub Profile URL')
    # profile_visibility = models.CharField(
    #     max_length=20,
    #     choices=[('Public', 'Public'), ('Alumni Only', 'Alumni Only'), ('Private', 'Private')],
    #     default='Alumni Only',
    # )
    # directory_consent = models.BooleanField(default=True)

    @property
    def department_category(self):
        return self.DEPARTMENT_CATEGORY_MAP.get(self.department, 'Other')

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


class ExaminationQualification(models.Model):
    EXAM_CHOICES = [
        ('UGC NET', 'UGC NET'),
        ('SET', 'SET'),
        ('GATE', 'GATE'),
        ('WBCS', 'WBCS'),
        ('UPSC', 'UPSC'),
        ('Other', 'Other'),
    ]
    STATUS_CHOICES = [
        ('Qualified', 'Qualified'),
        ('Appeared', 'Appeared'),
    ]

    profile = models.ForeignKey(
        AlumniProfile,
        on_delete=models.CASCADE,
        related_name='exam_qualifications',
    )
    exam_name = models.CharField(max_length=100, choices=EXAM_CHOICES)
    subject = models.CharField(max_length=150, blank=True)
    year = models.IntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Qualified')

    class Meta:
        ordering = ['-year']

    def __str__(self):
        return f"{self.exam_name} ({self.year}) - {self.status}"
