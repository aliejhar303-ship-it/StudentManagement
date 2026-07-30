import csv
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q, Avg, Sum

from .models import Student, StaffMember, StudyResource, OnlineTest, TestQuestion, TestSubmission
from .forms import StudentForm, StaffForm, StudyResourceForm, OnlineTestForm, TestQuestionForm


# Helper function to check admin permission
def is_admin_user(user):
    return user.is_staff or user.is_superuser


# Helper function to get scoped queryset based on user role
def get_user_students_queryset(request):
    if is_admin_user(request.user):
        return Student.objects.all()
    return Student.objects.filter(user=request.user)


# Helper function to check student access permission
def can_access_student(user, student):
    if is_admin_user(user):
        return True
    return student.user == user


# ==========================================
# Staff & Payroll Views (STRICTLY ADMIN ONLY)
# ==========================================
@login_required
def staff_list(request):
    if not is_admin_user(request.user):
        messages.error(request, "Permission Denied: Staff & Salary management is restricted to Administrators.")
        return redirect("dashboard")

    search = request.GET.get("search", "").strip()
    staff_members = StaffMember.objects.all().order_by("-id")

    if search:
        staff_members = staff_members.filter(
            Q(name__icontains=search) |
            Q(designation__icontains=search) |
            Q(department__icontains=search) |
            Q(phone__icontains=search)
        )

    total_staff = staff_members.count()
    total_payroll = staff_members.aggregate(Sum("salary"))["salary__sum"] or 0
    total_departments = staff_members.values("department").distinct().count()

    return render(request, "students/staff_list.html", {
        "staff_members": staff_members,
        "total_staff": total_staff,
        "total_payroll": total_payroll,
        "total_departments": total_departments,
        "search": search,
        "staff_form": StaffForm(),
    })


@login_required
def add_staff(request):
    if not is_admin_user(request.user):
        messages.error(request, "Permission Denied: Staff management is restricted to Administrators.")
        return redirect("dashboard")

    if request.method == "POST":
        form = StaffForm(request.POST)
        if form.is_valid():
            staff = form.save()
            messages.success(request, f"Staff member '{staff.name}' added to payroll successfully!")
            return redirect("staff_list")
        else:
            messages.error(request, "Please correct the form errors.")
    else:
        form = StaffForm()

    return render(request, "students/add_staff.html", {"form": form})


@login_required
def edit_staff(request, id):
    if not is_admin_user(request.user):
        messages.error(request, "Permission Denied: Staff management is restricted to Administrators.")
        return redirect("dashboard")

    staff = get_object_or_404(StaffMember, id=id)

    if request.method == "POST":
        form = StaffForm(request.POST, instance=staff)
        if form.is_valid():
            form.save()
            messages.success(request, f"Staff record for '{staff.name}' updated successfully!")
            return redirect("staff_list")
    else:
        form = StaffForm(instance=staff)

    return render(request, "students/edit_staff.html", {"form": form, "staff": staff})


@login_required
def delete_staff(request, id):
    if not is_admin_user(request.user):
        messages.error(request, "Permission Denied: Staff management is restricted to Administrators.")
        return redirect("dashboard")

    staff = get_object_or_404(StaffMember, id=id)
    if request.method == "POST":
        name = staff.name
        staff.delete()
        messages.success(request, f"Staff record for '{name}' deleted.")

    return redirect("staff_list")


# ==========================================
# Study Notes & Lecture Materials Views
# ==========================================
@login_required
def resource_list(request):
    search = request.GET.get("search", "").strip()
    selected_course = request.GET.get("course", "").strip()
    selected_type = request.GET.get("type", "").strip()

    resources = StudyResource.objects.all().order_by("-id")

    if search:
        resources = resources.filter(
            Q(title__icontains=search) |
            Q(course__icontains=search) |
            Q(description__icontains=search)
        )

    if selected_course:
        resources = resources.filter(course=selected_course)

    if selected_type:
        resources = resources.filter(resource_type=selected_type)

    all_courses = StudyResource.objects.values_list("course", flat=True).distinct()

    return render(request, "students/resource_list.html", {
        "resources": resources,
        "search": search,
        "selected_course": selected_course,
        "selected_type": selected_type,
        "all_courses": all_courses,
        "resource_form": StudyResourceForm(),
    })


@login_required
def add_resource(request):
    if request.method == "POST":
        form = StudyResourceForm(request.POST)
        if form.is_valid():
            resource = form.save()
            messages.success(request, f"Study Resource '{resource.title}' uploaded successfully!")
            return redirect("resource_list")
        else:
            messages.error(request, "Please correct the form errors.")
    else:
        form = StudyResourceForm()

    return render(request, "students/add_resource.html", {"form": form})


@login_required
def delete_resource(request, id):
    if not is_admin_user(request.user):
        messages.error(request, "Permission Denied: Only administrators can remove study resources.")
        return redirect("resource_list")

    resource = get_object_or_404(StudyResource, id=id)
    if request.method == "POST":
        title = resource.title
        resource.delete()
        messages.success(request, f"Resource '{title}' deleted.")

    return redirect("resource_list")


# ==========================================
# Student Online Test & Quiz Views
# ==========================================
@login_required
def test_list(request):
    tests = OnlineTest.objects.all().annotate(question_count=Count("questions")).order_by("-id")
    user_submissions = TestSubmission.objects.filter(user=request.user).select_related("test")

    return render(request, "students/test_list.html", {
        "tests": tests,
        "user_submissions": user_submissions,
        "test_form": OnlineTestForm() if is_admin_user(request.user) else None,
    })


@login_required
def create_test(request):
    if not is_admin_user(request.user):
        messages.error(request, "Permission Denied: Only administrators can create online tests.")
        return redirect("test_list")

    if request.method == "POST":
        form = OnlineTestForm(request.POST)
        if form.is_valid():
            test = form.save()
            messages.success(request, f"Online Test '{test.title}' created! Now add questions.")
            return redirect("add_test_questions", test_id=test.id)
    else:
        form = OnlineTestForm()

    return render(request, "students/create_test.html", {"form": form})


@login_required
def add_test_questions(request, test_id):
    if not is_admin_user(request.user):
        messages.error(request, "Permission Denied.")
        return redirect("test_list")

    test = get_object_or_404(OnlineTest, id=test_id)
    questions = test.questions.all()

    if request.method == "POST":
        form = TestQuestionForm(request.POST)
        if form.is_valid():
            q = form.save(commit=False)
            q.test = test
            q.save()
            messages.success(request, "Question added to test!")
            return redirect("add_test_questions", test_id=test.id)
    else:
        form = TestQuestionForm()

    return render(request, "students/add_test_questions.html", {
        "test": test,
        "questions": questions,
        "form": form,
    })


@login_required
def take_test(request, test_id):
    test = get_object_or_404(OnlineTest, id=test_id)
    questions = test.questions.all()

    if not questions.exists():
        messages.warning(request, "This test does not have any questions added yet.")
        return redirect("test_list")

    if request.method == "POST":
        # Calculate Quiz Grade
        correct_count = 0
        total_q = questions.count()

        for q in questions:
            user_ans = request.POST.get(f"question_{q.id}")
            if user_ans and user_ans.upper() == q.correct_option.upper():
                correct_count += 1

        percentage = round((correct_count / total_q) * 100, 1) if total_q > 0 else 0
        passed = percentage >= test.passing_score

        submission = TestSubmission.objects.create(
            test=test,
            user=request.user,
            score=correct_count,
            total_questions=total_q,
            percentage=percentage,
            passed=passed
        )

        return render(request, "students/test_results.html", {
            "test": test,
            "submission": submission
        })

    return render(request, "students/take_test.html", {
        "test": test,
        "questions": questions
    })



# ==========================
# Register View
# ==========================
def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")

        if not username or not email or not password:
            return render(request, "students/register.html", {
                "error": "All fields are required!"
            })

        if password != confirm_password:
            return render(request, "students/register.html", {
                "error": "Passwords do not match!"
            })

        if User.objects.filter(username=username).exists():
            return render(request, "students/register.html", {
                "error": "Username already exists!"
            })

        if User.objects.filter(email=email).exists():
            return render(request, "students/register.html", {
                "error": "Email address is already registered!"
            })

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, "Account created successfully! Please log in.")
        return redirect("login")

    return render(request, "students/register.html")


# ==========================
# Login View
# ==========================
def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect("dashboard")

        return render(request, "students/login.html", {
            "error": "Invalid username or password"
        })

    return render(request, "students/login.html")


# ==========================
# Dashboard View
# ==========================
@login_required
def dashboard(request):
    students_qs = get_user_students_queryset(request)
    total_students = students_qs.count()
    unique_courses = students_qs.values("course").distinct().count()
    total_users_count = User.objects.count() if (request.user.is_staff or request.user.is_superuser) else None

    # Average Age calculation
    avg_age_dict = students_qs.aggregate(Avg("age"))
    avg_age = round(avg_age_dict["age__avg"] or 0, 1)

    # Recent 5 students
    recent_students = students_qs.select_related("user").order_by("-id")[:5]

    # Course breakdown for Chart 1
    course_stats = (
        students_qs.values("course")
        .annotate(total=Count("id"))
        .order_by("-total")[:6]
    )

    course_labels = [item["course"] for item in course_stats]
    course_data = [item["total"] for item in course_stats]

    # Age Group Demographics for Chart 2
    age_under_18 = students_qs.filter(age__lt=18).count()
    age_18_22 = students_qs.filter(age__gte=18, age__lte=22).count()
    age_23_26 = students_qs.filter(age__gte=23, age__lte=26).count()
    age_27_plus = students_qs.filter(age__gte=27).count()

    age_labels = ["Under 18", "18-22 yrs", "23-26 yrs", "27+ yrs"]
    age_data = [age_under_18, age_18_22, age_23_26, age_27_plus]

    # Course Summary Cards Grid (Top courses)
    course_summary = (
        students_qs.values("course")
        .annotate(total=Count("id"))
        .order_by("-total")[:8]
    )

    quick_form = StudentForm()

    return render(request, "students/dashboard.html", {
        "total_students": total_students,
        "unique_courses": unique_courses,
        "total_users_count": total_users_count,
        "avg_age": avg_age,
        "recent_students": recent_students,
        "course_labels_json": json.dumps(course_labels),
        "course_data_json": json.dumps(course_data),
        "age_labels_json": json.dumps(age_labels),
        "age_data_json": json.dumps(age_data),
        "course_summary": course_summary,
        "quick_form": quick_form,
    })


# ==========================
# Logout View
# ==========================
@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect("login")


# ==========================
# Student List View
# ==========================
@login_required
def student_list(request):
    search = request.GET.get("search", "").strip()
    selected_course = request.GET.get("course", "").strip()
    selected_user = request.GET.get("user", "").strip()

    students = get_user_students_queryset(request).select_related("user").order_by("-id")

    # Options for filtering
    if request.user.is_staff or request.user.is_superuser:
        all_courses = Student.objects.values_list("course", flat=True).distinct()
        all_users = User.objects.all().order_by("username")
    else:
        all_courses = Student.objects.filter(user=request.user).values_list("course", flat=True).distinct()
        all_users = None

    if search:
        students = students.filter(
            Q(name__icontains=search) |
            Q(course__icontains=search) |
            Q(phone__icontains=search) |
            Q(address__icontains=search) |
            Q(user__username__icontains=search)
        )

    if selected_course:
        students = students.filter(course=selected_course)

    if selected_user and (request.user.is_staff or request.user.is_superuser):
        students = students.filter(user__username=selected_user)

    total_filtered = students.count()
    total_students = get_user_students_queryset(request).count()

    paginator = Paginator(students, 8)
    page_number = request.GET.get("page")
    students_page = paginator.get_page(page_number)

    return render(request, "students/student_list.html", {
        "students": students_page,
        "total_students": total_students,
        "total_filtered": total_filtered,
        "search": search,
        "selected_course": selected_course,
        "selected_user": selected_user,
        "all_courses": all_courses,
        "all_users": all_users,
    })


# ==========================
# Student Detail View
# ==========================
@login_required
def student_detail(request, id):
    student = get_object_or_404(Student, id=id)

    if not can_access_student(request.user, student):
        messages.error(request, "Permission Denied: You do not have access to another user's student data.")
        return redirect("student_list")

    return render(request, "students/student_detail.html", {
        "student": student
    })


# ==========================
# Add Student View
# ==========================
@login_required
def add_student(request):
    if request.method == "POST":
        form = StudentForm(request.POST)

        if form.is_valid():
            student = form.save(commit=False)
            student.user = request.user
            student.save()

            messages.success(request, f"Student '{student.name}' added successfully!")
            return redirect("student_list")
        else:
            messages.error(request, "Please correct the errors in the form below.")
    else:
        form = StudentForm()

    return render(request, "students/add_student.html", {
        "form": form
    })


# ==========================
# Edit Student View
# ==========================
@login_required
def edit_student(request, id):
    student = get_object_or_404(Student, id=id)

    if not can_access_student(request.user, student):
        messages.error(request, "Permission Denied: You cannot edit another user's student record.")
        return redirect("student_list")

    if request.method == "POST":
        form = StudentForm(request.POST, instance=student)

        if form.is_valid():
            updated_student = form.save(commit=False)
            # Keep original owner
            updated_student.save()

            messages.success(request, f"Student '{updated_student.name}' updated successfully!")
            return redirect("student_list")
        else:
            messages.error(request, "Please correct the errors in the form below.")
    else:
        form = StudentForm(instance=student)

    return render(request, "students/edit_student.html", {
        "form": form,
        "student": student
    })


# ==========================
# Delete Student View
# ==========================
@login_required
def delete_student(request, id):
    student = get_object_or_404(Student, id=id)

    if not can_access_student(request.user, student):
        messages.error(request, "Permission Denied: You cannot delete another user's student record.")
        return redirect("student_list")

    if request.method == "POST":
        name = student.name
        student.delete()
        messages.success(request, f"Student '{name}' has been deleted.")

    return redirect("student_list")


# ==========================
# Export Students to CSV View
# ==========================
@login_required
def export_students_csv(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="students_export.csv"'

    writer = csv.writer(response)

    if request.user.is_staff or request.user.is_superuser:
        writer.writerow(["ID", "Name", "Age", "Phone", "Course", "Address", "Owner Username"])
        students = get_user_students_queryset(request).select_related("user").values_list(
            "id", "name", "age", "phone", "course", "address", "user__username"
        )
    else:
        writer.writerow(["ID", "Name", "Age", "Phone", "Course", "Address"])
        students = get_user_students_queryset(request).values_list(
            "id", "name", "age", "phone", "course", "address"
        )

    for student in students:
        writer.writerow(student)

    return response
