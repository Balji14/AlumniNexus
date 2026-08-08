import datetime

from django.test import TestCase
from django.urls import reverse

from accounts.models import User

from .models import Interview


class InterviewFlowTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(email="s@test.com", password="pw12345", name="S", role=User.Role.STUDENT)
        self.alumni = User.objects.create_user(email="a@test.com", password="pw12345", name="A", role=User.Role.ALUMNI)
        self.interview = Interview.objects.create(
            alumni=self.alumni, role_title="SDE-1", company="Acme",
            date=datetime.date.today(), time=datetime.time(10, 0), mode=Interview.Mode.ONLINE,
        )

    def test_student_cannot_create_slot(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(reverse("interviews:create")).status_code, 403)

    def test_alumni_creates_slot_for_self(self):
        self.client.force_login(self.alumni)
        response = self.client.post(reverse("interviews:create"), {
            "role_title": "SDE-2", "company": "Beta", "date": "2030-01-01", "time": "09:00",
            "mode": Interview.Mode.OFFLINE,
        })
        self.assertEqual(response.status_code, 302)
        slot = Interview.objects.get(role_title="SDE-2")
        self.assertEqual(slot.alumni, self.alumni)

    def test_student_books_open_slot(self):
        self.client.force_login(self.student)
        response = self.client.post(reverse("interviews:book", args=[self.interview.pk]))
        self.assertRedirects(response, reverse("interviews:list"))
        self.interview.refresh_from_db()
        self.assertEqual(self.interview.status, Interview.Status.FILLED)
        self.assertEqual(self.interview.booked_by, self.student)
        self.assertTrue(self.interview.meeting_link)

    def test_cannot_double_book(self):
        self.interview.book(self.student)
        other_student = User.objects.create_user(email="s2@test.com", password="pw12345", name="S2", role=User.Role.STUDENT)
        self.client.force_login(other_student)
        self.client.post(reverse("interviews:book", args=[self.interview.pk]))
        self.interview.refresh_from_db()
        self.assertEqual(self.interview.booked_by, self.student)  # unchanged

    def test_alumni_cannot_book(self):
        self.client.force_login(self.alumni)
        self.assertEqual(self.client.post(reverse("interviews:book", args=[self.interview.pk])).status_code, 403)
