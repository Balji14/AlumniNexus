from django.test import TestCase
from django.urls import reverse

from accounts.models import User

from .models import Referral


class ReferralVisibilityTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(email="s@test.com", password="pw12345", name="S", role=User.Role.STUDENT)
        self.alumni = User.objects.create_user(email="a@test.com", password="pw12345", name="A", role=User.Role.ALUMNI)
        self.admin = User.objects.create_user(email="ad@test.com", password="pw12345", name="Ad", role=User.Role.ADMIN)
        self.verified = Referral.objects.create(
            company="Acme", role_title="SDE", link="https://x.com", posted_by=self.alumni, verified=True,
        )
        self.pending = Referral.objects.create(
            company="Globex", role_title="SDE2", link="https://y.com", posted_by=self.alumni, verified=False,
        )

    def test_student_only_sees_verified(self):
        self.client.force_login(self.student)
        response = self.client.get(reverse("referrals:list"))
        referrals = list(response.context["referrals"])
        self.assertEqual(referrals, [self.verified])

    def test_alumni_sees_verified_plus_own_pending(self):
        self.client.force_login(self.alumni)
        response = self.client.get(reverse("referrals:list"))
        referrals = set(response.context["referrals"])
        self.assertEqual(referrals, {self.verified, self.pending})

    def test_student_cannot_post_referral(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(reverse("referrals:post")).status_code, 403)

    def test_alumni_post_is_unverified_by_default(self):
        self.client.force_login(self.alumni)
        response = self.client.post(reverse("referrals:post"), {
            "company": "NewCo", "role_title": "Dev", "link": "https://newco.com",
            "job_type": Referral.JobType.FULL_TIME,
        })
        self.assertEqual(response.status_code, 302)
        referral = Referral.objects.get(company="NewCo")
        self.assertFalse(referral.verified)

    def test_admin_post_is_auto_verified(self):
        self.client.force_login(self.admin)
        response = self.client.post(reverse("referrals:post"), {
            "company": "AdminCo", "role_title": "Dev", "link": "https://adminco.com",
            "job_type": Referral.JobType.FULL_TIME,
        })
        self.assertEqual(response.status_code, 302)
        referral = Referral.objects.get(company="AdminCo")
        self.assertTrue(referral.verified)
