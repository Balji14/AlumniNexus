import uuid

from django.conf import settings
from django.db import models


class Interview(models.Model):
    class Mode(models.TextChoices):
        ONLINE = "Online", "Online"
        OFFLINE = "Offline", "Offline"

    class Status(models.TextChoices):
        OPEN = "Open", "Open"
        FILLED = "Filled", "Filled"

    # Real FK instead of the original free-text alumni name string.
    alumni = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="interview_slots",
        limit_choices_to={"role": "alumni"},
    )
    role_title = models.CharField(max_length=150)
    company = models.CharField(max_length=150)
    date = models.DateField()
    time = models.TimeField()
    mode = models.CharField(max_length=10, choices=Mode.choices)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)
    booked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="booked_interviews",
    )
    meeting_link = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["date", "time"]

    def __str__(self):
        return f"{self.role_title} @ {self.company} ({self.alumni.name})"

    def book(self, student):
        self.status = self.Status.FILLED
        self.booked_by = student
        self.meeting_link = f"https://meet.jit.si/alumninexus-{uuid.uuid4()}"
        self.save()
