from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required

from .models import Student
from .forms import StudentForm


# ==========================
# Register
# ==========================
def register_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]
        password = request.POST["password"]

        if User.objects.filter(username=username).exists():
            return render(request, "students/register.html", {
                "error": "Username already exists!"
            })

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        return redirect("login")

    return render(request, "students/register.html")


# ==========================
# Login
# ==========================
def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect("dashboard")

        return render(request, "students/login.html", {
            "error": "Invalid Username or Password"
        })

    return render(request, "students/login.html")


# ==========================
# Dashboard
# ==========================
@login_required
def dashboard(request):
    total_students = Student.objects.count()

    return render(request, "students/dashboard.html", {
        "total_students": total_students
    })


# ==========================
# Logout
# ==========================
def logout_view(request):
    logout(request)
    return redirect("login")


# ==========================
# Student List
# ==========================
@login_required
def student_list(request):
    search = request.GET.get("search")

    if search:
        students = Student.objects.filter(name__icontains=search)
    else:
        students = Student.objects.all()

    total_students = students.count()

    return render(request, "students/student_list.html", {
        "students": students,
        "total_students": total_students,
        "search": search,
    })


# ==========================
# Add Student
# ==========================
@login_required
def add_student(request):
    if request.method == "POST":
        form = StudentForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("student_list")

    else:
        form = StudentForm()

    return render(request, "students/add_student.html", {
        "form": form
    })


# ==========================
# Edit Student
# ==========================
@login_required
def edit_student(request, id):
    student = get_object_or_404(Student, id=id)

    if request.method == "POST":
        form = StudentForm(request.POST, instance=student)

        if form.is_valid():
            form.save()
            return redirect("student_list")

    else:
        form = StudentForm(instance=student)

    return render(request, "students/add_student.html", {
        "form": form
    })


# ==========================
# Delete Student
# ==========================
@login_required
def delete_student(request, id):
    student = get_object_or_404(Student, id=id)
    student.delete()

    return redirect("student_list")