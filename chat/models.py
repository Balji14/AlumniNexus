from django.conf import settings
from django.db import models


class Message(models.Model):
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_messages"
    )
    receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="received_messages"
    )
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        indexes = [models.Index(fields=["sender", "receiver"])]

    def __str__(self):
        return f"{self.sender_id} -> {self.receiver_id}: {self.content[:30]}"


def room_name_for(user_id_a, user_id_b):
    """Deterministic room name so both participants join the same Channels group."""
    a, b = sorted([int(user_id_a), int(user_id_b)])
    return f"{a}-{b}"
