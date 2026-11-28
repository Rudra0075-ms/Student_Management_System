from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Student


User = get_user_model()


class StudentAccessTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="SafePassword!824")
        self.bob = User.objects.create_user(username="bob", password="SafePassword!824")
        self.alice_student = Student.objects.create(
            name="Alice Student", email="alice.student@example.com", age=20, owner=self.alice
        )
        self.bob_student = Student.objects.create(
            name="Bob Student", email="bob.student@example.com", age=21, owner=self.bob
        )

    def test_regular_user_only_sees_own_records(self):
        self.client.force_login(self.alice)
        response = self.client.get(reverse("student_list"))
        self.assertContains(response, "Alice Student")
        self.assertNotContains(response, "Bob Student")

    def test_regular_user_cannot_edit_another_users_record(self):
        self.client.force_login(self.alice)
        response = self.client.get(reverse("edit_student", args=[self.bob_student.pk]))
        self.assertEqual(response.status_code, 404)

    def test_regular_user_cannot_delete_another_users_record(self):
        self.client.force_login(self.alice)
        response = self.client.post(reverse("delete_student", args=[self.bob_student.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Student.objects.filter(pk=self.bob_student.pk).exists())

    def test_new_student_is_owned_by_authenticated_user(self):
        self.client.force_login(self.alice)
        response = self.client.post(reverse("add_student"), {
            "name": "New Student",
            "email": "new.student@example.com",
            "age": 19,
        })
        self.assertRedirects(response, reverse("student_list"))
        student = Student.objects.get(email="new.student@example.com")
        self.assertEqual(student.owner, self.alice)

    def test_logout_requires_post(self):
        self.client.force_login(self.alice)
        response = self.client.get(reverse("logout"))
        self.assertEqual(response.status_code, 405)
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_staff_can_view_records_across_accounts(self):
        staff = User.objects.create_user(
            username="staff", password="SafePassword!824", is_staff=True
        )
        self.client.force_login(staff)
        response = self.client.get(reverse("student_list"))
        self.assertContains(response, "Alice Student")
        self.assertContains(response, "Bob Student")

    def test_student_pages_require_authentication(self):
        response = self.client.get(reverse("student_list"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('student_list')}")
