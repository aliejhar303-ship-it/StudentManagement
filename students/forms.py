from django import forms
from .models import Student, StaffMember, StudyResource, OnlineTest, TestQuestion

COURSE_CHOICES = [
    ('', 'Select a Course'),
    ('Computer Science', 'Computer Science'),
    ('Information Technology', 'Information Technology'),
    ('Data Science', 'Data Science'),
    ('Software Engineering', 'Software Engineering'),
    ('Business Administration', 'Business Administration'),
    ('Electrical Engineering', 'Electrical Engineering'),
    ('Mechanical Engineering', 'Mechanical Engineering'),
    ('Cyber Security', 'Cyber Security'),
    ('Artificial Intelligence', 'Artificial Intelligence'),
    ('Other', 'Other'),
]

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            "name",
            "age",
            "phone",
            "course",
            "address",
        ]
        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter full student name",
                "autocomplete": "off"
            }),
            "age": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Age (e.g. 20)",
                "min": 1,
                "max": 120
            }),
            "phone": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "10-digit phone number",
                "pattern": "[0-9]{10}",
                "title": "Please enter a valid 10-digit phone number"
            }),
            "course": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter course name (e.g. Computer Science)",
                "list": "course-suggestions"
            }),
            "address": forms.Textarea(attrs={
                "class": "form-control",
                "placeholder": "Enter full street address",
                "rows": 3
            }),
        }
        labels = {
            "name": "Student Full Name",
            "age": "Age",
            "phone": "Phone Number",
            "course": "Enrolled Course",
            "address": "Address Details",
        }


# ==========================================
# Staff & Payroll Form (Admin Only)
# ==========================================
class StaffForm(forms.ModelForm):
    class Meta:
        model = StaffMember
        fields = ["name", "designation", "department", "email", "phone", "salary"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Full Staff Name"}),
            "designation": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Senior Professor, Lab Assistant"}),
            "department": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Computer Science, Admin"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "email@institution.edu"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "Contact Phone"}),
            "salary": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Monthly Salary (₹)", "step": "500"}),
        }


# ==========================================
# Study Resource & Notes Form
# ==========================================
class StudyResourceForm(forms.ModelForm):
    class Meta:
        model = StudyResource
        fields = ["title", "course", "resource_type", "content_link", "description"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Resource Title (e.g. Algorithms Lecture Notes)"}),
            "course": forms.TextInput(attrs={"class": "form-control", "placeholder": "Course Name", "list": "course-suggestions"}),
            "resource_type": forms.Select(attrs={"class": "form-select"}),
            "content_link": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://drive.google.com/... or https://youtube.com/..."}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Short summary or instructions...", "rows": 3}),
        }


# ==========================================
# Online Test & Question Forms
# ==========================================
class OnlineTestForm(forms.ModelForm):
    class Meta:
        model = OnlineTest
        fields = ["title", "course", "duration_minutes", "passing_score"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Quiz Title (e.g. Python & Data Structures Quiz)"}),
            "course": forms.TextInput(attrs={"class": "form-control", "placeholder": "Course Name", "list": "course-suggestions"}),
            "duration_minutes": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Duration in minutes (e.g. 15)", "min": 1}),
            "passing_score": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Pass Percentage % (e.g. 50)", "min": 10, "max": 100}),
        }


class TestQuestionForm(forms.ModelForm):
    class Meta:
        model = TestQuestion
        fields = ["question_text", "option_a", "option_b", "option_c", "option_d", "correct_option"]
        widgets = {
            "question_text": forms.Textarea(attrs={"class": "form-control", "placeholder": "Enter Question Text", "rows": 3}),
            "option_a": forms.TextInput(attrs={"class": "form-control", "placeholder": "Option A"}),
            "option_b": forms.TextInput(attrs={"class": "form-control", "placeholder": "Option B"}),
            "option_c": forms.TextInput(attrs={"class": "form-control", "placeholder": "Option C"}),
            "option_d": forms.TextInput(attrs={"class": "form-control", "placeholder": "Option D"}),
            "correct_option": forms.Select(attrs={"class": "form-select"}),
        }
