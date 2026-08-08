from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models


class Podcast(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    # Real FK instead of the original string user-id field.
    alumni = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="podcasts",
        limit_choices_to={"role": "alumni"},
    )
    audio = models.FileField(
        upload_to="podcasts/",
        validators=[FileExtensionValidator(allowed_extensions=["mp3", "wav", "m4a"])],
    )
    transcript = models.TextField(blank=True)
    is_public = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
