from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Student


User = get_user_model()


class StudentAccountIsolationTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="StrongTestPass!239")
        self.bob = User.objects.create_user(username="bob", password="StrongTestPass!239")
        self.alice_student = Student.objects.create(
            name="Alice Student", email="alice.student@example.com", age=20, created_by=self.alice
        )
        self.bob_student = Student.objects.create(
            name="Bob Student", email="bob.student@example.com", age=21, created_by=self.bob
        )
        self.client.force_login(self.alice)

    def test_directory_only_shows_current_users_records(self):
        response = self.client.get(reverse("student_list"))
        self.assertContains(response, "Alice Student")
        self.assertNotContains(response, "Bob Student")

    def test_user_cannot_edit_or_delete_another_users_record(self):
        edit_response = self.client.get(reverse("edit_student", args=[self.bob_student.pk]))
        delete_response = self.client.post(reverse("delete_student", args=[self.bob_student.pk]))
        self.assertEqual(edit_response.status_code, 404)
        self.assertEqual(delete_response.status_code, 404)
        self.assertTrue(Student.objects.filter(pk=self.bob_student.pk).exists())

    def test_new_student_is_assigned_to_signed_in_user(self):
        response = self.client.post(reverse("add_student"), {
            "name": "New Student",
            "email": "new.student@example.com",
            "age": 19,
        })
        self.assertRedirects(response, reverse("student_list"))
        student = Student.objects.get(email="new.student@example.com")
        self.assertEqual(student.created_by, self.alice)

    def test_logout_requires_post(self):
        response = self.client.get(reverse("logout"))
        self.assertEqual(response.status_code, 405)
        self.client.post(reverse("logout"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_weak_password_is_rejected_during_signup(self):
        self.client.logout()
        response = self.client.post(reverse("signup"), {
            "username": "newuser",
            "password1": "password",
            "password2": "password",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="newuser").exists())


class StaffDirectoryTests(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user(
            username="registrar", password="StrongTestPass!239", is_staff=True
        )
        self.user = User.objects.create_user(username="student", password="StrongTestPass!239")
        self.record = Student.objects.create(
            name="Unassigned legacy record", email="legacy@example.com", age=22
        )

    def test_staff_can_see_unassigned_legacy_records(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse("student_list"))
        self.assertContains(response, "Unassigned legacy record")

    def test_regular_user_cannot_see_unassigned_legacy_records(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("student_list"))
        self.assertNotContains(response, "Unassigned legacy record")


class HealthCheckTests(TestCase):
    def test_health_endpoint_reports_database_readiness(self):
        response = self.client.get(reverse("health_check"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok", "database": "ok"})

    def test_health_endpoint_rejects_non_get_requests(self):
        response = self.client.post(reverse("health_check"))
        self.assertEqual(response.status_code, 405)
