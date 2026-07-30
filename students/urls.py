from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path("", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("logout/", views.logout_view, name="logout"),

    # Student Management
    path("students/", views.student_list, name="student_list"),
    path("student/<int:id>/", views.student_detail, name="student_detail"),
    path("add/", views.add_student, name="add_student"),
    path("edit/<int:id>/", views.edit_student, name="edit_student"),
    path("delete/<int:id>/", views.delete_student, name="delete_student"),
    path("export/csv/", views.export_students_csv, name="export_csv"),

    # Staff & Payroll Management (Admin Only)
    path("staff/", views.staff_list, name="staff_list"),
    path("staff/add/", views.add_staff, name="add_staff"),
    path("staff/edit/<int:id>/", views.edit_staff, name="edit_staff"),
    path("staff/delete/<int:id>/", views.delete_staff, name="delete_staff"),

    # Study Notes & Lecture Materials
    path("resources/", views.resource_list, name="resource_list"),
    path("resources/add/", views.add_resource, name="add_resource"),
    path("resources/delete/<int:id>/", views.delete_resource, name="delete_resource"),

    # Online Tests & Quizzes
    path("tests/", views.test_list, name="test_list"),
    path("tests/create/", views.create_test, name="create_test"),
    path("tests/<int:test_id>/questions/", views.add_test_questions, name="add_test_questions"),
    path("tests/<int:test_id>/take/", views.take_test, name="take_test"),
]
