from django.conf import settings
from django.db import models


class Referral(models.Model):
    class JobType(models.TextChoices):
        FULL_TIME = "Full-time", "Full-time"
        INTERNSHIP = "Internship", "Internship"
        PART_TIME = "Part-time", "Part-time"
        CONTRACT = "Contract", "Contract"

    company = models.CharField(max_length=150)
    role_title = models.CharField(max_length=150)
    link = models.URLField()
    location = models.CharField(max_length=150, blank=True)
    job_type = models.CharField(max_length=20, choices=JobType.choices, default=JobType.FULL_TIME)
    deadline = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to="referrals/", null=True, blank=True)
    posted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="referrals"
    )
    # Closes the original bug where the frontend read a `verified` field that
    # never existed on the schema. Students only see verified referrals by
    # default; admins verify via the adminpanel moderation queue.
    verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.role_title} @ {self.company}"
