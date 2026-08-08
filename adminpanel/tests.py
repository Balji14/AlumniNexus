from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from referrals.models import Referral


class AdminPanelTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(email="ad@test.com", password="pw12345", name="Ad", role=User.Role.ADMIN)
        self.student = User.objects.create_user(email="s@test.com", password="pw12345", name="S", role=User.Role.STUDENT)
        self.alumni = User.objects.create_user(email="a@test.com", password="pw12345", name="A", role=User.Role.ALUMNI)

    def test_non_admin_cannot_reach_dashboard(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(reverse("adminpanel:dashboard")).status_code, 403)

    def test_admin_can_toggle_user_active(self):
        self.client.force_login(self.admin)
        self.client.post(reverse("adminpanel:user_toggle_active", args=[self.student.pk]))
        self.student.refresh_from_db()
        self.assertFalse(self.student.is_active)

    def test_admin_cannot_deactivate_self(self):
        self.client.force_login(self.admin)
        self.client.post(reverse("adminpanel:user_toggle_active", args=[self.admin.pk]))
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)

    def test_admin_can_change_role(self):
        self.client.force_login(self.admin)
        self.client.post(reverse("adminpanel:user_change_role", args=[self.student.pk]), {"role": User.Role.ALUMNI})
        self.student.refresh_from_db()
        self.assertEqual(self.student.role, User.Role.ALUMNI)

    def test_admin_can_verify_referral(self):
        referral = Referral.objects.create(
            company="Acme", role_title="SDE", link="https://x.com", posted_by=self.alumni, verified=False,
        )
        self.client.force_login(self.admin)
        self.client.post(reverse("adminpanel:referral_verify", args=[referral.pk]))
        referral.refresh_from_db()
        self.assertTrue(referral.verified)
