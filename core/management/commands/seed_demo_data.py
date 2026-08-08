import datetime

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from accounts.models import User
from insights.models import CompanyReview, InterviewExperience, SuccessStory
from interviews.models import Interview
from podcasts.models import Podcast
from referrals.models import Referral
from resources.models import Resource


class Command(BaseCommand):
    help = "Seed a small set of demo student/alumni/admin users and sample content for manual QA."

    def handle(self, *args, **options):
        admin, created = User.objects.get_or_create(
            email="admin@alumnexus.test",
            defaults={"name": "Ada Admin", "role": User.Role.ADMIN, "is_staff": True, "is_superuser": True},
        )
        if created:
            admin.set_password("DemoPass123!")
            admin.save()

        alumni, created = User.objects.get_or_create(
            email="alumni@alumnexus.test",
            defaults={
                "name": "Alice Alumni", "role": User.Role.ALUMNI, "phone": "9990001111",
                "batch": "CSE '19", "company": "Acme Corp",
                "skills": "React, System Design", "bio": "SDE-2 at Acme Corp, happy to mentor.",
            },
        )
        if created:
            alumni.set_password("DemoPass123!")
            alumni.save()

        student, created = User.objects.get_or_create(
            email="student@alumnexus.test",
            defaults={"name": "Sam Student", "role": User.Role.STUDENT, "phone": "9990002222"},
        )
        if created:
            student.set_password("DemoPass123!")
            student.save()

        Referral.objects.get_or_create(
            company="Acme Corp", role_title="Software Engineer Intern", posted_by=alumni,
            defaults={
                "link": "https://example.com/careers/acme",
                "location": "Remote",
                "job_type": Referral.JobType.INTERNSHIP,
                "description": "Great internship opportunity for penultimate-year students.",
                "verified": True,
            },
        )
        Referral.objects.get_or_create(
            company="Globex", role_title="Backend Developer", posted_by=alumni,
            defaults={
                "link": "https://example.com/careers/globex",
                "location": "Bengaluru",
                "job_type": Referral.JobType.FULL_TIME,
                "description": "Awaiting admin verification.",
                "verified": False,
            },
        )

        resource, created = Resource.objects.get_or_create(
            book_name="Data Structures Notes", branch="CSE", subject="DSA", uploaded_by=alumni,
        )
        if created:
            resource.file.save("dsa_notes.pdf", ContentFile(b"%PDF-1.4 demo placeholder"), save=True)

        Interview.objects.get_or_create(
            alumni=alumni, role_title="SDE-1", company="Acme Corp",
            defaults={
                "date": datetime.date.today() + datetime.timedelta(days=7),
                "time": datetime.time(15, 0),
                "mode": Interview.Mode.ONLINE,
            },
        )

        podcast, created = Podcast.objects.get_or_create(
            title="My Journey into Tech", alumni=alumni,
            defaults={"description": "A short demo podcast.", "is_public": True},
        )
        if created:
            podcast.audio.save("demo.mp3", ContentFile(b"ID3demoplaceholder"), save=True)

        CompanyReview.objects.get_or_create(
            company="Acme Corp", posted_by=alumni,
            defaults={"rating": 5, "review": "Great culture and mentorship.", "verified": True},
        )
        SuccessStory.objects.get_or_create(
            title="From campus to Acme Corp", posted_by=alumni,
            defaults={"story": "Persistence and consistent practice got me there.", "verified": True},
        )
        InterviewExperience.objects.get_or_create(
            title="My Acme Corp SDE-2 Interview", company="Acme Corp", posted_by=alumni,
            defaults={"content": "Focused on system design and DSA fundamentals.", "verified": True},
        )

        self.stdout.write(self.style.SUCCESS(
            "Seeded demo users: admin@alumnexus.test / alumni@alumnexus.test / "
            "student@alumnexus.test (password: DemoPass123!)"
        ))
