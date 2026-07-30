from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from students.models import Student, StaffMember, StudyResource, OnlineTest, TestQuestion, TestSubmission


class StudentManagementSecurityTestCase(TestCase):
    def setUp(self):
        self.client = Client()

        # Create Regular User 1
        self.user1 = User.objects.create_user(
            username="user1",
            email="user1@example.com",
            password="password123"
        )
        self.student1 = Student.objects.create(
            user=self.user1,
            name="Alice Wonder",
            age=20,
            phone="1112223333",
            course="Computer Science",
            address="100 First St"
        )

        # Create Regular User 2
        self.user2 = User.objects.create_user(
            username="user2",
            email="user2@example.com",
            password="password123"
        )
        self.student2 = Student.objects.create(
            user=self.user2,
            name="Bob Builder",
            age=25,
            phone="4445556666",
            course="Data Science",
            address="200 Second St"
        )

        # Create Superuser / Admin
        self.admin = User.objects.create_superuser(
            username="adminuser",
            email="admin@example.com",
            password="adminpassword123"
        )

    def test_regular_user_isolation_dashboard(self):
        # User 1 dashboard should ONLY contain Alice, NOT Bob
        self.client.login(username="user1", password="password123")
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Alice Wonder")
        self.assertNotContains(response, "Bob Builder")

    def test_cross_user_detail_access_denied(self):
        # User 1 attempting to view User 2's student (Bob) -> should be denied
        self.client.login(username="user1", password="password123")
        response = self.client.get(reverse("student_detail", args=[self.student2.id]))
        self.assertEqual(response.status_code, 302)  # Redirected to list
        # Check that Bob was not modified
        self.assertTrue(Student.objects.filter(id=self.student2.id).exists())

    def test_cross_user_edit_access_denied(self):
        # User 1 attempting to edit User 2's student (Bob) -> should be denied
        self.client.login(username="user1", password="password123")
        response = self.client.post(reverse("edit_student", args=[self.student2.id]), {
            "name": "Bob Hacked",
            "age": 26,
            "phone": "4445556666",
            "course": "Data Science",
            "address": "Hacked St"
        })
        self.assertEqual(response.status_code, 302)
        self.student2.refresh_from_db()
        self.assertEqual(self.student2.name, "Bob Builder")

    def test_cross_user_delete_access_denied(self):
        # User 1 attempting to delete User 2's student (Bob) -> should be denied
        self.client.login(username="user1", password="password123")
        response = self.client.post(reverse("delete_student", args=[self.student2.id]))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Student.objects.filter(id=self.student2.id).exists())

    def test_admin_super_view_all_students(self):
        # Admin login -> should see BOTH Alice and Bob
        self.client.login(username="adminuser", password="adminpassword123")
        response = self.client.get(reverse("student_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Alice Wonder")
        self.assertContains(response, "Bob Builder")
        self.assertContains(response, "user1")
        self.assertContains(response, "user2")

    def test_admin_can_edit_any_student(self):
        # Admin editing User 1's student -> allowed
        self.client.login(username="adminuser", password="adminpassword123")
        response = self.client.post(reverse("edit_student", args=[self.student1.id]), {
            "name": "Alice Super-Updated",
            "age": 21,
            "phone": "1112223333",
            "course": "Computer Science",
            "address": "100 First St"
        })
        self.assertEqual(response.status_code, 302)
        self.student1.refresh_from_db()
        self.assertEqual(self.student1.name, "Alice Super-Updated")

    def test_regular_user_blocked_from_staff_payroll(self):
        # Regular User 1 attempting to access staff list -> should be blocked and redirected
        self.client.login(username="user1", password="password123")
        response = self.client.get(reverse("staff_list"))
        self.assertEqual(response.status_code, 302)

    def test_admin_can_access_and_add_staff_payroll(self):
        # Admin login -> create staff member and view total payroll
        self.client.login(username="adminuser", password="adminpassword123")
        response = self.client.post(reverse("add_staff"), {
            "name": "Dr. Alan Turing",
            "designation": "Senior Professor",
            "department": "Computer Science",
            "email": "turing@university.edu",
            "phone": "9998887777",
            "salary": 85000.00
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(StaffMember.objects.filter(name="Dr. Alan Turing").exists())

        # Check staff list page
        response = self.client.get(reverse("staff_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Dr. Alan Turing")
        self.assertContains(response, "85000")

    def test_study_resource_flow(self):
        self.client.login(username="user1", password="password123")
        # Add resource
        response = self.client.post(reverse("add_resource"), {
            "title": "Python Data Structures Notes",
            "course": "Computer Science",
            "resource_type": "Notes Document",
            "content_link": "https://example.com/notes.pdf",
            "description": "Lecture 1 notes"
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(StudyResource.objects.filter(title="Python Data Structures Notes").exists())

        # View resource list
        response = self.client.get(reverse("resource_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Python Data Structures Notes")

    def test_online_quiz_grading(self):
        self.client.login(username="adminuser", password="adminpassword123")
        test_obj = OnlineTest.objects.create(
            title="Sample Science Quiz",
            course="Computer Science",
            duration_minutes=10,
            passing_score=50
        )
        q1 = TestQuestion.objects.create(
            test=test_obj,
            question_text="What is 2 + 2?",
            option_a="3", option_b="4", option_c="5", option_d="6",
            correct_option="B"
        )

        # Student takes test
        self.client.login(username="user1", password="password123")
        response = self.client.post(reverse("take_test", args=[test_obj.id]), {
            f"question_{q1.id}": "B"
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "CONGRATULATIONS")
        self.assertTrue(TestSubmission.objects.filter(user=self.user1, test=test_obj, passed=True).exists())



