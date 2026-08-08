from django.test import TestCase
from django.urls import reverse

from .models import User


class UserManagerTests(TestCase):
    def test_create_user_uses_email_as_identifier(self):
        user = User.objects.create_user(email="a@test.com", password="pw12345", name="A")
        self.assertEqual(user.email, "a@test.com")
        self.assertTrue(user.check_password("pw12345"))
        self.assertEqual(user.role, User.Role.STUDENT)
        self.assertFalse(user.is_staff)

    def test_create_superuser_sets_admin_role_and_flags(self):
        user = User.objects.create_superuser(email="root@test.com", password="pw12345")
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertEqual(user.role, User.Role.ADMIN)

    def test_admin_role_forces_is_staff_on_save(self):
        user = User.objects.create_user(email="b@test.com", password="pw12345", name="B")
        user.role = User.Role.ADMIN
        user.save()
        self.assertTrue(user.is_staff)


class RegistrationLoginTests(TestCase):
    def test_register_creates_user_and_logs_in(self):
        response = self.client.post(reverse("accounts:register"), {
            "name": "New Student",
            "email": "new@test.com",
            "phone": "1234567890",
            "role": User.Role.STUDENT,
            "password1": "S3curePass!23",
            "password2": "S3curePass!23",
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(email="new@test.com").exists())
        response = self.client.get(reverse("core:dashboard"))
        self.assertEqual(response.status_code, 302)  # logged in, redirected to role dashboard

    def test_register_cannot_self_assign_admin_role(self):
        form = self.client.get(reverse("accounts:register")).context["form"]
        choices = dict(form.fields["role"].choices)
        self.assertNotIn(User.Role.ADMIN, choices)

    def test_login_with_email(self):
        User.objects.create_user(email="login@test.com", password="pw12345", name="L")
        response = self.client.post(reverse("accounts:login"), {
            "username": "login@test.com",
            "password": "pw12345",
        })
        self.assertEqual(response.status_code, 302)


class DashboardRoutingTests(TestCase):
    def test_dashboard_redirects_by_role(self):
        student = User.objects.create_user(email="s@test.com", password="pw12345", name="S", role=User.Role.STUDENT)
        alumni = User.objects.create_user(email="al@test.com", password="pw12345", name="Al", role=User.Role.ALUMNI)
        admin = User.objects.create_user(email="ad@test.com", password="pw12345", name="Ad", role=User.Role.ADMIN)

        self.client.force_login(student)
        self.assertRedirects(self.client.get(reverse("core:dashboard")), reverse("core:student_dashboard"))

        self.client.force_login(alumni)
        self.assertRedirects(self.client.get(reverse("core:dashboard")), reverse("core:alumni_dashboard"))

        self.client.force_login(admin)
        self.assertRedirects(self.client.get(reverse("core:dashboard")), reverse("adminpanel:dashboard"))
