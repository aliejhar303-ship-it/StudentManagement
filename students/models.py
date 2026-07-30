from django.db import models
from django.contrib.auth.models import User
from django.core.validators import (
    MinValueValidator,
    MaxValueValidator,
    RegexValidator,
    MinLengthValidator,
)

phone_validator = RegexValidator(
    regex=r'^\d{10}$',
    message="Phone number must be 10 digits."
)


class Student(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="students"
    )

    name = models.CharField(max_length=100)

    age = models.IntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(120)
        ]
    )

    phone = models.CharField(
        max_length=10,
        validators=[phone_validator]
    )

    course = models.CharField(max_length=100)

    address = models.TextField(
        validators=[MinLengthValidator(5)]
    )

    def __str__(self):
        return self.name


# ==========================================
# Admin-Only Staff & Payroll Model
# ==========================================
class StaffMember(models.Model):
    name = models.CharField(max_length=100)
    designation = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    joining_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.designation})"


# ==========================================
# Study Notes & Lecture Materials Model
# ==========================================
RESOURCE_TYPES = [
    ('Lecture Video', 'Lecture Video'),
    ('Notes Document', 'Notes Document'),
    ('Assignment', 'Assignment'),
]

class StudyResource(models.Model):
    title = models.CharField(max_length=200)
    course = models.CharField(max_length=100)
    resource_type = models.CharField(max_length=50, choices=RESOURCE_TYPES, default='Notes Document')
    content_link = models.URLField(help_text="Link to lecture video, document, or PDF")
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.course}] {self.title}"


# ==========================================
# Online Test & Quiz Models
# ==========================================
class OnlineTest(models.Model):
    title = models.CharField(max_length=200)
    course = models.CharField(max_length=100)
    duration_minutes = models.IntegerField(default=15)
    passing_score = models.IntegerField(default=50, help_text="Passing percentage threshold")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.course})"


class TestQuestion(models.Model):
    OPTION_CHOICES = [
        ('A', 'Option A'),
        ('B', 'Option B'),
        ('C', 'Option C'),
        ('D', 'Option D'),
    ]

    test = models.ForeignKey(OnlineTest, on_delete=models.CASCADE, related_name="questions")
    question_text = models.TextField()
    option_a = models.CharField(max_length=200)
    option_b = models.CharField(max_length=200)
    option_c = models.CharField(max_length=200)
    option_d = models.CharField(max_length=200)
    correct_option = models.CharField(max_length=1, choices=OPTION_CHOICES)

    def __str__(self):
        return f"Q: {self.question_text[:50]}"


class TestSubmission(models.Model):
    test = models.ForeignKey(OnlineTest, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    score = models.IntegerField()
    total_questions = models.IntegerField()
    percentage = models.FloatField()
    passed = models.BooleanField(default=False)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.test.title}: {self.percentage}%"