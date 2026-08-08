from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class ModeratedContent(models.Model):
    """Shared shape for alumni-authored content that needs admin verification
    before students see it — same pattern as Referral.verified."""

    posted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True
        ordering = ["-created_at"]


class CompanyReview(ModeratedContent):
    company = models.CharField(max_length=150)
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    review = models.TextField()

    def __str__(self):
        return f"{self.company} ({self.rating}/5) by {self.posted_by.name}"

    @property
    def star_range(self):
        return range(self.rating)


class SuccessStory(ModeratedContent):
    title = models.CharField(max_length=200)
    story = models.TextField()

    def __str__(self):
        return self.title


class InterviewExperience(ModeratedContent):
    title = models.CharField(max_length=200)
    company = models.CharField(max_length=150)
    content = models.TextField()

    def __str__(self):
        return f"{self.title} @ {self.company}"
