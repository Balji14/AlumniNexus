from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from accounts.models import User

from .models import Podcast


class PodcastPermissionTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(email="s@test.com", password="pw12345", name="S", role=User.Role.STUDENT)
        self.alumni = User.objects.create_user(email="a@test.com", password="pw12345", name="A", role=User.Role.ALUMNI)
        self.other_alumni = User.objects.create_user(email="a2@test.com", password="pw12345", name="A2", role=User.Role.ALUMNI)
        self.admin = User.objects.create_user(email="ad@test.com", password="pw12345", name="Ad", role=User.Role.ADMIN)

    def test_student_cannot_upload(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(reverse("podcasts:upload")).status_code, 403)

    def test_alumni_uploads_podcast(self):
        self.client.force_login(self.alumni)
        audio = SimpleUploadedFile("ep1.mp3", b"ID3fake", content_type="audio/mpeg")
        response = self.client.post(reverse("podcasts:upload"), {
            "title": "Episode 1", "description": "desc", "audio": audio, "is_public": True,
        })
        self.assertEqual(response.status_code, 302)
        podcast = Podcast.objects.get(title="Episode 1")
        self.assertEqual(podcast.alumni, self.alumni)

    def test_only_owner_or_admin_can_delete(self):
        podcast = Podcast.objects.create(
            title="Ep", alumni=self.alumni,
            audio=SimpleUploadedFile("ep.mp3", b"ID3fake"),
        )
        self.client.force_login(self.other_alumni)
        response = self.client.post(reverse("podcasts:delete", args=[podcast.pk]))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Podcast.objects.filter(pk=podcast.pk).exists())

        self.client.force_login(self.admin)
        response = self.client.post(reverse("podcasts:delete", args=[podcast.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Podcast.objects.filter(pk=podcast.pk).exists())
