from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from accounts.models import User

from .models import Resource


class ResourcePermissionTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(email="s@test.com", password="pw12345", name="S", role=User.Role.STUDENT)
        self.alumni = User.objects.create_user(email="a@test.com", password="pw12345", name="A", role=User.Role.ALUMNI)

    def test_student_cannot_reach_upload_view(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(reverse("resources:upload")).status_code, 403)

    def test_alumni_can_upload(self):
        self.client.force_login(self.alumni)
        pdf = SimpleUploadedFile("notes.pdf", b"%PDF-1.4 fake", content_type="application/pdf")
        response = self.client.post(reverse("resources:upload"), {
            "branch": "CSE", "subject": "OS", "book_name": "OS Notes", "file": pdf,
        })
        self.assertEqual(response.status_code, 302)
        resource = Resource.objects.get(book_name="OS Notes")
        self.assertEqual(resource.uploaded_by, self.alumni)

    def test_upload_rejects_disallowed_extension(self):
        self.client.force_login(self.alumni)
        exe = SimpleUploadedFile("virus.exe", b"MZ", content_type="application/octet-stream")
        response = self.client.post(reverse("resources:upload"), {
            "branch": "CSE", "subject": "OS", "book_name": "Bad File", "file": exe,
        })
        self.assertEqual(response.status_code, 200)  # re-renders form with errors
        self.assertFalse(Resource.objects.filter(book_name="Bad File").exists())

    def test_upload_rejects_oversized_file(self):
        self.client.force_login(self.alumni)
        big = SimpleUploadedFile("big.pdf", b"0" * (21 * 1024 * 1024), content_type="application/pdf")
        response = self.client.post(reverse("resources:upload"), {
            "branch": "CSE", "subject": "OS", "book_name": "Big File", "file": big,
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Resource.objects.filter(book_name="Big File").exists())

    def test_list_requires_login(self):
        response = self.client.get(reverse("resources:list"))
        self.assertEqual(response.status_code, 302)
