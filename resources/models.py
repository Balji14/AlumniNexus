from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models

ALLOWED_EXTENSIONS = ["pdf", "docx", "pptx"]
MAX_FILE_SIZE_BYTES = 20 * 1024 * 1024  # 20MB


class Resource(models.Model):
    branch = models.CharField(max_length=100)
    subject = models.CharField(max_length=150)
    book_name = models.CharField(max_length=200)
    file = models.FileField(
        upload_to="resources/",
        validators=[FileExtensionValidator(allowed_extensions=ALLOWED_EXTENSIONS)],
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="uploaded_resources",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.book_name} ({self.branch}/{self.subject})"
